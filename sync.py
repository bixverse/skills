# /// script
# requires-python = ">=3.12"
# dependencies = ["beartype", "click"]
# ///
"""Mirror each skill in `sources.toml` from its origin's newest release tag.

uv run sync.py           # update skills/ in place
uv run sync.py --check   # exit 1 if skills/ lags the origins
"""

from __future__ import annotations

import fnmatch
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import click
from beartype import beartype

###########
# Globals #
###########

ROOT: Path = Path(__file__).resolve().parent
SKILLS_DIR: Path = ROOT / "skills"
STAMP_FILE: str = ".bixverse-version"

###########
# Helpers #
###########


@beartype
def git(*args: str, cwd: Path | None = None) -> str:
    """Run git and return stdout."""
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


@beartype
def version_key(version: str) -> tuple[int, ...]:
    """Sort key for a dotted version; non-numeric parts sort as 0."""
    return tuple(int(p) if p.isdigit() else 0 for p in re.split(r"[.-]", version))


@beartype
def latest_tag(repo: str, pattern: str) -> tuple[str, str]:
    """Return the newest tag matching `pattern` and its version.

    Raises:
        click.ClickException: If no tag matches.
    """
    prefix = pattern.split("*", 1)[0]
    out = git("ls-remote", "--tags", "--refs", f"https://github.com/{repo}.git")
    tags = [line.rsplit("refs/tags/", 1)[1] for line in out.splitlines()]
    # `v*` also matches tags like `vendor-x`; keep only tags with a version
    versions = {
        t: t[len(prefix) :]
        for t in tags
        if fnmatch.fnmatchcase(t, pattern)
        and re.fullmatch(r"\d+(\.\d+)*", t[len(prefix) :])
    }
    if not versions:
        raise click.ClickException(f"{repo}: no tag matches {pattern!r}")
    tag = max(versions, key=lambda t: version_key(versions[t]))
    return tag, versions[tag]


@beartype
def fetch(repo: str, tag: str, path: str, dest: Path) -> None:
    """Copy `path` of `repo` at `tag` into `dest`, replacing what is there."""
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp)
        git(
            "clone", "--quiet", "--depth=1", "--filter=blob:none", "--sparse",
            f"--branch={tag}", f"https://github.com/{repo}.git", str(clone),
        )  # fmt: skip
        git("sparse-checkout", "set", "--no-cone", path, cwd=clone)
        src = clone / path
        if not (src / "SKILL.md").is_file():
            raise click.ClickException(f"{repo}@{tag}: no SKILL.md under {path}")
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(
            src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.py[co]")
        )


@beartype
def check_frontmatter(name: str, skill: Path) -> None:
    """Fail unless SKILL.md has `name: <name>` and a description."""
    text = (skill / "SKILL.md").read_text()
    head = text.split("---", 2)[1] if text.startswith("---") else ""
    if not re.search(rf"^name:\s*{re.escape(name)}\s*$", head, re.MULTILINE):
        raise click.ClickException(f"{name}: frontmatter `name` does not match")
    if not re.search(r"^description:\s*\S", head, re.MULTILINE):
        raise click.ClickException(f"{name}: frontmatter has no description")


@beartype
def tree_digest(path: Path) -> dict[str, bytes]:
    """Relative path to contents for every file under `path`."""
    if not path.is_dir():
        return {}
    return {
        p.relative_to(path).as_posix(): p.read_bytes()
        for p in sorted(path.rglob("*"))
        if p.is_file()
    }


########
# Main #
########


@click.command()
@click.option("--check", is_flag=True, help="Report drift, write nothing.")
@beartype
def main(*, check: bool) -> None:
    """Mirror every skill in sources.toml into skills/<name>/."""
    sources = tomllib.loads((ROOT / "sources.toml").read_text())
    drift = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, src in sources.items():
            tag, version = latest_tag(src["repo"], src["tag"])
            staged = Path(tmp) / name
            fetch(src["repo"], tag, src["path"], staged)
            (staged / STAMP_FILE).write_text(version + "\n")
            check_frontmatter(name, staged)

            target = SKILLS_DIR / name
            changed = tree_digest(staged) != tree_digest(target)
            click.echo(
                f"{'changed' if changed else 'ok':<8} {name:<16} {src['repo']}@{tag}"
            )
            if changed:
                drift.append(f"{name} {version}")
                if not check:
                    shutil.rmtree(target, ignore_errors=True)
                    shutil.copytree(staged, target)

        known = set(sources)
        for stray in SKILLS_DIR.glob("*/") if SKILLS_DIR.is_dir() else []:
            if stray.name not in known:
                click.echo(f"{'removed':<8} {stray.name}")
                drift.append(f"remove {stray.name}")
                if not check:
                    shutil.rmtree(stray)

    # The workflow turns this into the commit message
    if drift and (out := os.environ.get("GITHUB_OUTPUT")):
        with open(out, "a") as f:
            f.write(f"summary={', '.join(drift)}\n")
    if check and drift:
        sys.exit(1)


if __name__ == "__main__":
    main()
