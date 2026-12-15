[![sync](https://github.com/bixverse/skills/actions/workflows/sync.yml/badge.svg)](https://github.com/bixverse/skills/actions/workflows/sync.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

# skills

## Description

Agent skills for the bixverse packages. A skill teaches Claude Code, Codex or
any other agent that reads the [Agent Skills](https://agentskills.io) format
how to use a package: the API, the conventions and the gotchas. No more
agents guessing at function names that don't exist.

The skills are written and versioned in the package repos. This repo mirrors
them, so you can pull all of them in with one command.

## What's in it

| Skill | Package | Language |
|---|---|---|
| `bixverse` | [bixverse](https://github.com/GregorLueg/bixverse) | R |
| `bixverse-gpu` | [bixverse.gpu](https://github.com/GregorLueg/bixverse.gpu) | R |
| `bixverse-python` | [bixverse](https://github.com/bixverse/bixverse-rs) | Python |
| `genewalkr` | [genewalkR](https://github.com/GregorLueg/genewalkR) | R |

## Install

```sh
npx skills add bixverse/skills                        # pick from the list
npx skills add bixverse/skills -s bixverse-python -g  # one skill, user-wide
npx skills update                                     # after a package release
```

Using bun? Swap `npx` for `bunx`, e.g. `bunx skills add bixverse/skills`.

Each skill follows the latest release of its package. Pinned to an older
version? Install the skill from the package instead, so it matches what you
run: `bixverse skill install` in Python, `bixverse::install_agent_skill()` in
R.

## Contributing

Don't edit `skills/`. Everything in there is copied once a day from each
package's latest release by `.github/workflows/sync.yml`, and the next sync
overwrites it. Fix a skill in its package and it lands here with the next
release. To add a skill, add an entry to `sources.toml`.
