# Rules for coding agents in voqalize/plugin

This repository is the Voqalize plugin for coding agents, and its only source. It is
edited here, by pull request; nothing is generated or copied into it from another
repository. It is public: no secrets, organization or agent ids, keys or internal
service names in anything you commit.

## Layout

The repository root is the plugin.

| Path | What it is |
|---|---|
| `.claude-plugin/plugin.json` | The plugin manifest (Claude Code, Codex, Copilot CLI): listing fields and the Voqalize MCP server. |
| `.claude-plugin/marketplace.json` | The marketplace "voqalize" with one plugin, "voqalize", whose source is `"./"`. |
| `.claude-plugin/icon.png` | The plugin icon. |
| `.cursor-plugin/plugin.json` | The Cursor manifest. Keep its fields in step with `.claude-plugin/plugin.json`. |
| `gemini-extension.json` | The Gemini CLI extension manifest. |
| `skills/<name>/SKILL.md` | One skill per folder. Its front matter `name` is the folder name, and it has a `description`. `reference/` and `evals/` beside it are optional. |
| `scripts/check.py` | The layout and link check CI runs. Standard library only. |
| `.github/workflows/check.yml` | CI. |
| `README.md` | The front page: what the plugin is, install, the pinned SDK install, contributing. |
| `AGENTS.md` | This file. `CLAUDE.md` is a symlink to it, and the only symlink allowed. |

## Branches and releases

- `main` is the default branch and the released plugin that users install. `dev` is
  where work lands: pull requests target `dev`.
- A release fast-forwards `main` to a `dev` commit that passed CI. Check it is a fast
  forward, then push that commit to `main`:

  ```sh
  git fetch origin
  git merge-base --is-ancestor origin/main <sha> && git push origin <sha>:refs/heads/main
  ```

  Never a merge commit on `main`, never a commit made on `main` directly.
- Never force-push, to any branch.
- No GitHub Releases and no tags. Gemini CLI installs the latest release when a
  repository has one, so a release or tag would freeze Gemini users on it instead of
  `main`.

## Writing skills

- Skills link the docs pages on docs.voqalize.com for facts (tool names and
  arguments, limits, rules, APIs) and never restate them, so a skill cannot drift
  from the product. Link the page, or its Markdown twin (`.md`) when an agent reads it.
- The Stage skills link [Stage](https://docs.voqalize.com/build/stage/) and the other
  docs pages, never the voqalize/voqalize repository or paths inside it.
- No install lines for our packages (`pip install voqalize-agent-sdk`, `npm install
  @voqalize/...`) in skills: the Anthropic plugin directory does not allow a plugin
  to install packages. The only install lines are the pinned ones in the README's
  "Install the SDK" section.
- Plain words, short sentences. Keep each skill's front matter `description` saying
  what it does and when to use it.

## The SDK pins in the README

"Install the SDK" pins exact versions with checksums. When `voqalize-agent-sdk`,
`@voqalize/client-transport` or `@voqalize/stage` releases, bump that section in one
commit: the versions, the PyPI SHA-256 of both files (wheel, then source archive,
from `https://pypi.org/pypi/voqalize-agent-sdk/<version>/json`) and each npm
`integrity` (`npm view <package>@<version> dist.integrity`).

## Before you open a pull request

```sh
python3 scripts/check.py
claude plugin validate .
```

CI runs the same checks on every pull request and push to `dev` and `main`.
