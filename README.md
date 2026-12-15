# bixverse skills

Agent skills for the bixverse packages, for Claude Code, Codex and any other
agent that reads the [Agent Skills](https://agentskills.io) format.

```bash
npx skills add bixverse/skills                       # pick from the list
npx skills add bixverse/skills -s bixverse-python -g # one skill, user-wide
npx skills update                                    # after a package release
```

| skill | package |
|---|---|
| `bixverse` | [bixverse](https://github.com/GregorLueg/bixverse) (R) |
| `bixverse-gpu` | [bixverse.gpu](https://github.com/GregorLueg/bixverse.gpu) (R) |
| `bixverse-python` | [bixverse](https://github.com/bixverse/bixverse-rs) (Python) |
| `genewalkr` | [genewalkR](https://github.com/GregorLueg/genewalkR) (R) |

Each skill follows the latest release of its package. If you pin an older
version, install the skill from the package instead, so it matches what you
run: `bixverse skill install` in Python, `bixverse::install_agent_skill()` in
R.

## Do not edit `skills/`

Everything under `skills/` is copied from the package repos by
`.github/workflows/sync.yml`, daily and on every release. Fix a skill in its
package; it lands here with the next release. To add a skill, add an entry to
`sources.toml`.

A release job can trigger the sync straight away:

```bash
gh api repos/bixverse/skills/dispatches -f event_type=skill-release
```
