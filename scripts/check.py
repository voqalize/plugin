#!/usr/bin/env python3
"""Check the plugin repository: JSON files, layout, skill front matter, relative links.

Run from anywhere: python3 scripts/check.py
Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_SYMLINKS = {Path("CLAUDE.md")}
REQUIRED = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    "gemini-extension.json",
    "README.md",
    "AGENTS.md",
    "LICENSE",
]
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")

errors: list[str] = []


def files() -> list[Path]:
    out = []
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if rel.parts[0] == ".git":
            continue
        out.append(rel)
    return sorted(out)


def check_json(all_files: list[Path]) -> None:
    for rel in all_files:
        if rel.suffix == ".json" and not (ROOT / rel).is_symlink():
            try:
                json.loads((ROOT / rel).read_text(encoding="utf-8"))
            except ValueError as e:
                errors.append(f"{rel}: invalid JSON: {e}")


def check_layout(all_files: list[Path]) -> None:
    for name in REQUIRED:
        if not (ROOT / name).is_file():
            errors.append(f"{name}: missing")
    for rel in all_files:
        if (ROOT / rel).is_symlink() and rel not in ALLOWED_SYMLINKS:
            errors.append(f"{rel}: symlinks are not allowed (only CLAUDE.md -> AGENTS.md)")
    claude = ROOT / "CLAUDE.md"
    if not claude.is_symlink() or claude.readlink() != Path("AGENTS.md"):
        errors.append("CLAUDE.md: must be a symlink to AGENTS.md")

    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    sources = [p.get("source") for p in market.get("plugins", [])]
    if sources != ["./"]:
        errors.append(f'.claude-plugin/marketplace.json: plugin source must be "./", got {sources}')
    for manifest in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"):
        repo = json.loads((ROOT / manifest).read_text()).get("repository")
        if repo != "https://github.com/voqalize/plugin":
            errors.append(f"{manifest}: repository must be https://github.com/voqalize/plugin")


def front_matter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    fields = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip("'\"")
    return fields


def check_skills() -> None:
    skills = ROOT / "skills"
    folders = sorted(p for p in skills.iterdir() if p.is_dir())
    if not folders:
        errors.append("skills/: no skills")
    for folder in folders:
        skill = folder / "SKILL.md"
        rel = skill.relative_to(ROOT)
        if not skill.is_file():
            errors.append(f"{rel}: missing")
            continue
        fm = front_matter(skill.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"{rel}: no front matter")
            continue
        if fm.get("name") != folder.name:
            errors.append(f"{rel}: name {fm.get('name')!r} does not match folder {folder.name!r}")
        if not fm.get("description"):
            errors.append(f"{rel}: no description")


def check_links(all_files: list[Path]) -> None:
    docs = [Path("README.md"), Path("AGENTS.md")]
    docs += [r for r in all_files if r.parts[0] == "skills" and r.suffix == ".md"]
    for rel in docs:
        if (ROOT / rel).is_symlink():
            continue
        text = (ROOT / rel).read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                continue
            path = unquote(target.split("#", 1)[0])
            resolved = (ROOT / rel).parent / path
            if not resolved.exists():
                errors.append(f"{rel}: broken link {target}")
            elif ROOT not in resolved.resolve().parents and resolved.resolve() != ROOT:
                errors.append(f"{rel}: link leaves the repository: {target}")


def main() -> int:
    all_files = files()
    check_json(all_files)
    if not errors:
        check_layout(all_files)
    check_skills()
    check_links(all_files)
    for e in errors:
        print(f"error: {e}")
    if errors:
        print(f"{len(errors)} error(s)")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
