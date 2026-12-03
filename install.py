"""Install shared coding guidelines and skills under the user home directory."""

import argparse
import fcntl
import json
import logging
import re
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Backups:
    """Keep the original paths of replaced items in a private directory."""

    home: Path
    state: Path
    root: Path | None = None

    def destination(self, path: Path) -> Path:
        """Reserve a backup path for an item."""
        if self.root is None:
            self.root = Path(tempfile.mkdtemp(prefix="backup-", dir=self.state))
        saved = self.root / path.relative_to(self.home)
        saved.parent.mkdir(parents=True, exist_ok=True)
        return saved

    def copy(self, path: Path) -> None:
        """Save a file or symbolic link before you replace it."""
        saved = self.destination(path)
        shutil.copy2(path, saved, follow_symlinks=False)
        logging.info("Backup: %s", saved)

    def move(self, path: Path) -> Path:
        """Move an item out of its active path and save it."""
        saved = self.destination(path)
        path.rename(saved)
        logging.info("Backup: %s", saved)
        return saved


def render_rule(source: Path) -> bytes:
    """Build a Claude rule and keep the Markdown body byte for byte."""
    parts = re.split(rb"^---\r?\n", source.read_bytes(), maxsplit=2, flags=re.MULTILINE)
    if len(parts) != 3 or parts[0] or not parts[2].strip():
        raise ValueError(f"Invalid frontmatter in {source}")

    _, header, body = parts
    try:
        frontmatter = yaml.safe_load(header)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid frontmatter in {source}: {error}") from error

    metadata = frontmatter.get("metadata") if isinstance(frontmatter, dict) else None
    paths = metadata.get("claude-paths") if isinstance(metadata, dict) else None
    if (
        not isinstance(paths, list)
        or not paths
        or not all(isinstance(path, str) and path.strip() for path in paths)
    ):
        raise ValueError(
            f"Expected a list of globs in metadata.claude-paths in {source}"
        )

    entries = "".join(f"  - {json.dumps(path, ensure_ascii=False)}\n" for path in paths)
    return f"---\npaths:\n{entries}---\n".encode() + body


def install_item(path: Path, item: Path | bytes, backups: Backups) -> None:
    """Prepare a file or link before you replace the active item."""
    target = item if isinstance(item, Path) else None
    is_link = path.is_symlink()
    if is_link and target == path.readlink():
        return
    if not is_link and isinstance(item, bytes) and path.is_file():
        if path.read_bytes() == item:
            return

    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".install-", dir=path.parent) as stage:
        prepared = Path(stage) / "item"
        if isinstance(item, Path):
            prepared.symlink_to(item)
        else:
            prepared.write_bytes(item)

        moved = None
        if not is_link and path.is_dir():
            if target is None or not target.is_dir():
                raise ValueError(f"Expected a file at {path}")
            moved = backups.move(path)
        elif is_link or path.exists():
            backups.copy(path)

        try:
            prepared.replace(path)
        except OSError:
            if moved is not None:
                moved.rename(path)
            raise
    logging.info("Installed %s", path)


def retire_rule(path: Path, content: bytes, backups: Backups) -> None:
    """Move an old rule only if its data matches the generated rule."""
    is_link = path.is_symlink()
    if not is_link and not path.exists():
        return
    if not is_link and path.is_file() and path.read_bytes() == content:
        backups.move(path)
    else:
        logging.warning("Kept %s. Check it for duplicate language guidelines.", path)


def install(repo: Path, home: Path) -> None:
    """Install each item after all source rules pass validation."""
    guidelines = repo / "AGENTS.md"
    if not guidelines.is_file():
        raise ValueError(f"Missing {guidelines}")
    rules = {
        source.parent.name: render_rule(source)
        for source in sorted(repo.glob("languages/*/SKILL.md"))
    }
    if not rules:
        raise ValueError("No language skills found.")
    skills = sorted(repo.glob("skills/*/SKILL.md"))

    claude = home / ".claude"
    codex = home / ".codex"
    codex_skills = home / ".agents" / "skills"
    state = home / ".agent-config"
    state.mkdir(mode=0o700, exist_ok=True)
    backups = Backups(home, state)

    with (state / "install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        install_item(claude / "CLAUDE.md", guidelines, backups)
        install_item(codex / "AGENTS.md", guidelines, backups)
        for name, content in rules.items():
            install_item(codex_skills / name, repo / "languages" / name, backups)
            install_item(claude / "rules" / f"{name}.md", content, backups)
            old_name = name.removesuffix("-guidelines")
            if old_name != name:
                retire_rule(claude / "rules" / f"{old_name}.md", content, backups)

        for source in skills:
            folder = source.parent
            install_item(codex_skills / folder.name, folder, backups)
            install_item(claude / "skills" / folder.name, folder, backups)

    override = codex / "AGENTS.override.md"
    if override.is_file() and override.read_bytes().strip():
        logging.warning("Codex uses %s before AGENTS.md.", override)


def main() -> None:
    """Read the installer options and report installation errors."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        install(
            Path(__file__).resolve().parent,
            Path.home().resolve(strict=True),
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
