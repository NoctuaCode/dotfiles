#!/usr/bin/env python3
"""Snapshot, verify, and restore this repository's explicitly allowlisted dotfiles."""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib
from typing import Any, Iterable


REPO = Path(__file__).resolve().parent
MANIFEST_PATH = REPO / "dotfiles.toml"
FILES_DIR = REPO / "files"
STATE_DIR = REPO / "state"
ASUSD_DIR = Path("/etc/asusd")

DENIED_DIRECTORY_NAMES = {
    ".gnupg",
    ".ssh",
    "cache",
    "cookies",
    "logs",
    "sessions",
}
DENIED_FILE_NAMES = {
    ".credentials.json",
    "auth.json",
    "credentials.json",
    "history.jsonl",
    "known_hosts",
    "privatekey.pem",
    "private_key.pem",
    "session.json",
}
DENIED_SUFFIXES = (
    ".db",
    ".db-shm",
    ".db-wal",
    ".sqlite",
    ".sqlite-shm",
    ".sqlite-wal",
)
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(rb"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(rb"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"),
    re.compile(
        rb"(?im)^\s*(?:export\s+)?(?:[A-Z0-9]+_)*(?:API_KEY|ACCESS_TOKEN|REFRESH_TOKEN|PASSWORD|CLIENT_SECRET)"
        rb"\s*[:=]\s*[\"']?([A-Za-z0-9_./+=-]{16,})"
    ),
)
STRUCTURED_CONFIG_SUFFIXES = {".conf", ".ini", ".json", ".jsonc", ".toml", ".yaml", ".yml"}
STRUCTURED_SECRET_PATTERNS = (
    re.compile(
        rb"""(?im)["']?[A-Z0-9_.-]*(?:API[_-]?KEY|TOKEN|SECRET|PASSWORD|AUTHORIZATION|CREDENTIALS?)"""
        rb"""["']?\s*[:=]\s*["']([^"'\r\n]{8,})["']"""
    ),
    re.compile(
        rb"""(?i)\b(?:authorization|proxy-authorization)\b["']?\s*[:=]\s*["']"""
        rb"""((?:bearer|basic)\s+[^"'\r\n]{8,})"""
    ),
    re.compile(
        rb"""(?i)--(?:api[_-]?key|token|secret|password)["'\s,:=]{1,8}["']?"""
        rb"""([A-Za-z0-9._~+/-]{8,})"""
    ),
)


class DotfilesError(RuntimeError):
    pass


def load_manifest() -> dict[str, Any]:
    try:
        manifest = tomllib.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise DotfilesError(f"cannot read {MANIFEST_PATH}: {error}") from error
    if manifest.get("version") != 1:
        raise DotfilesError("unsupported manifest version")
    for key in ("paths", "optional_paths", "exclude"):
        values = manifest.get(key, [])
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise DotfilesError(f"manifest {key!r} must be an array of strings")
    placeholder = manifest.get("home_placeholder")
    if not isinstance(placeholder, str) or not placeholder:
        raise DotfilesError("manifest home_placeholder must be a non-empty string")
    return manifest


def safe_relative(value: str) -> Path:
    pure = PurePosixPath(value)
    if pure.is_absolute() or not pure.parts or any(part in ("", ".", "..") for part in pure.parts):
        raise DotfilesError(f"unsafe manifest path: {value!r}")
    return Path(*pure.parts)


def is_excluded(relative: Path, patterns: list[str]) -> bool:
    value = relative.as_posix()
    return any(fnmatch.fnmatch(value, pattern) for pattern in patterns)


def collect_sources(home: Path, manifest: dict[str, Any]) -> dict[Path, Path]:
    patterns = manifest["exclude"]
    selected: dict[Path, Path] = {}

    def add_path(relative: Path, required: bool) -> None:
        source = home / relative
        if not source.exists() and not source.is_symlink():
            if required:
                raise DotfilesError(f"required source is missing: {source}")
            return
        if is_excluded(relative, patterns):
            return
        if source.is_symlink() or source.is_file():
            selected[relative] = source
            return
        if not source.is_dir():
            raise DotfilesError(f"unsupported source type: {source}")

        for root, directories, filenames in os.walk(source, followlinks=False):
            root_path = Path(root)
            root_relative = root_path.relative_to(home)
            kept_directories: list[str] = []
            for name in directories:
                child = root_path / name
                child_relative = root_relative / name
                if is_excluded(child_relative, patterns):
                    continue
                if child.is_symlink():
                    selected[child_relative] = child
                else:
                    kept_directories.append(name)
            directories[:] = kept_directories
            for name in filenames:
                child = root_path / name
                child_relative = root_relative / name
                if not is_excluded(child_relative, patterns):
                    selected[child_relative] = child

    for value in manifest["paths"]:
        add_path(safe_relative(value), required=True)
    for value in manifest["optional_paths"]:
        add_path(safe_relative(value), required=False)
    return dict(sorted(selected.items(), key=lambda item: item[0].as_posix()))


def decode_text(data: bytes) -> str | None:
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def normalize_bytes(data: bytes, home: Path, placeholder: str) -> bytes:
    text = decode_text(data)
    if text is None:
        return data
    return text.replace(str(home), placeholder).encode("utf-8")


def render_bytes(data: bytes, home: Path, placeholder: str) -> bytes:
    text = decode_text(data)
    if text is None:
        return data
    return text.replace(placeholder, str(home)).encode("utf-8")


def copy_source(source: Path, destination: Path, home: Path, placeholder: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    metadata = source.lstat()
    if stat.S_ISLNK(metadata.st_mode):
        target = os.readlink(source).replace(str(home), placeholder)
        destination.symlink_to(target)
        return
    if not stat.S_ISREG(metadata.st_mode):
        raise DotfilesError(f"unsupported source type: {source}")
    data = normalize_bytes(source.read_bytes(), home, placeholder)
    destination.write_bytes(data)
    destination.chmod(stat.S_IMODE(metadata.st_mode))


def iter_tree_entries(root: Path) -> Iterable[Path]:
    if not root.exists():
        return []
    entries: list[Path] = []
    for current, directories, filenames in os.walk(root, followlinks=False):
        current_path = Path(current)
        kept_directories: list[str] = []
        for name in directories:
            child = current_path / name
            if child.is_symlink():
                entries.append(child)
            else:
                kept_directories.append(name)
        directories[:] = kept_directories
        entries.extend(current_path / name for name in filenames)
    return sorted(entries, key=lambda path: path.relative_to(root).as_posix())


def scan_tree(root: Path) -> list[str]:
    findings: list[str] = []
    for path in iter_tree_entries(root):
        relative = path.relative_to(root)
        lowered_parts = tuple(part.lower() for part in relative.parts)
        basename = lowered_parts[-1]
        if any(part in DENIED_DIRECTORY_NAMES for part in lowered_parts[:-1]):
            findings.append(f"denied state directory: {relative}")
            continue
        if basename in DENIED_FILE_NAMES or basename.endswith(DENIED_SUFFIXES):
            findings.append(f"denied sensitive/state file: {relative}")
            continue
        if path.is_symlink():
            continue
        data = path.read_bytes()
        matched = any(pattern.search(data) for pattern in SECRET_PATTERNS)
        if not matched and path.suffix.lower() in STRUCTURED_CONFIG_SUFFIXES:
            for pattern in STRUCTURED_SECRET_PATTERNS:
                for candidate in pattern.finditer(data):
                    value = candidate.group(1).strip()
                    if (
                        b"${" in value
                        or b"{{" in value
                        or value.startswith(b"$")
                        or value.startswith(b"<")
                        or value.upper() in {b"REDACTED", b"[REDACTED]"}
                    ):
                        continue
                    matched = True
                    break
                if matched:
                    break
        if matched:
            findings.append(f"possible embedded secret: {relative}")
    return findings

def scan_repository() -> list[str]:
    findings: list[str] = []
    for root in (FILES_DIR, STATE_DIR):
        for finding in scan_tree(root):
            findings.append(f"{root.name}/{finding}")
    return findings


def run_output(command: list[str], *, env: dict[str, str] | None = None) -> str | None:
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True, env=env)
    except OSError:
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def capture_state(destination: Path, home: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment["HOME"] = str(home)

    if shutil.which("dconf"):
        dump = run_output(["dconf", "dump", "/"], env=environment)
        if dump is not None:
            (destination / "dconf.ini").write_text(dump + ("\n" if dump else ""), encoding="utf-8")

    omarchy_state: dict[str, str] = {}
    if shutil.which("omarchy"):
        for key, command in (
            ("theme", ["omarchy", "theme", "current"]),
            ("font", ["omarchy", "font", "current"]),
            ("version", ["omarchy", "version"]),
        ):
            value = run_output(command, env=environment)
            if value:
                omarchy_state[key] = value
        background = home / ".local/state/omarchy/current/background"
        if background.exists() or background.is_symlink():
            omarchy_state["background"] = Path(os.path.realpath(background)).name
    if omarchy_state:
        (destination / "omarchy.json").write_text(
            json.dumps(omarchy_state, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    # asusd keeps its system-wide configuration (profiles, fan curves, Aura) in
    # /etc; restoring it needs root, so apply leaves it to the user.
    asusd_configs = sorted(ASUSD_DIR.glob("*.ron")) if ASUSD_DIR.is_dir() else []
    if asusd_configs:
        (destination / "asusd").mkdir()
        for config in asusd_configs:
            shutil.copy2(config, destination / "asusd" / config.name)


def replace_tree(staged: Path, destination: Path) -> None:
    backup = REPO / f".{destination.name}-old"
    if backup.exists():
        shutil.rmtree(backup)
    if destination.exists():
        destination.rename(backup)
    try:
        staged.rename(destination)
    except Exception:
        if backup.exists() and not destination.exists():
            backup.rename(destination)
        raise
    if backup.exists():
        shutil.rmtree(backup)


def snapshot(home: Path, *, capture_runtime_state: bool) -> None:
    manifest = load_manifest()
    sources = collect_sources(home, manifest)
    placeholder = manifest["home_placeholder"]

    with tempfile.TemporaryDirectory(prefix=".snapshot-", dir=REPO) as temporary:
        stage = Path(temporary)
        staged_files = stage / "files"
        staged_state = stage / "state"
        staged_files.mkdir()
        for relative, source in sources.items():
            copy_source(source, staged_files / relative, home, placeholder)

        if capture_runtime_state:
            capture_state(staged_state, home)
        elif STATE_DIR.exists():
            shutil.copytree(STATE_DIR, staged_state, symlinks=True)
        else:
            staged_state.mkdir()

        findings = scan_tree(stage)
        if findings:
            details = "\n".join(f"  - {finding}" for finding in findings)
            raise DotfilesError(f"snapshot rejected by secret/state policy:\n{details}")

        replace_tree(staged_files, FILES_DIR)
        replace_tree(staged_state, STATE_DIR)

    print(f"snapshotted {len(sources)} files from {home}")


def expected_symlink(source: Path, home: Path, placeholder: str) -> str:
    return os.readlink(source).replace(placeholder, str(home))


def same_as_source(source: Path, target: Path, home: Path, placeholder: str) -> bool:
    source_metadata = source.lstat()
    if stat.S_ISLNK(source_metadata.st_mode):
        return target.is_symlink() and os.readlink(target) == expected_symlink(source, home, placeholder)
    if target.is_symlink() or not target.is_file():
        return False
    expected = render_bytes(source.read_bytes(), home, placeholder)
    if target.read_bytes() != expected:
        return False
    return stat.S_IMODE(target.stat().st_mode) == stat.S_IMODE(source_metadata.st_mode)


def install_source(source: Path, target: Path, home: Path, placeholder: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.parent / f".{target.name}.dotfiles-{os.getpid()}"
    if temporary.exists() or temporary.is_symlink():
        if temporary.is_dir() and not temporary.is_symlink():
            shutil.rmtree(temporary)
        else:
            temporary.unlink()

    metadata = source.lstat()
    if stat.S_ISLNK(metadata.st_mode):
        temporary.symlink_to(expected_symlink(source, home, placeholder))
    else:
        temporary.write_bytes(render_bytes(source.read_bytes(), home, placeholder))
        temporary.chmod(stat.S_IMODE(metadata.st_mode))
    os.replace(temporary, target)


def backup_existing(target: Path, backup_target: Path) -> None:
    backup_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(target), str(backup_target))


def activate(home: Path, manifest: dict[str, Any], backup_root: Path) -> None:
    if home.resolve() != Path.home().resolve():
        raise DotfilesError("--activate is only allowed for the current HOME")
    environment = os.environ.copy()
    environment["HOME"] = str(home)

    dconf_state = STATE_DIR / "dconf.ini"
    if dconf_state.exists() and shutil.which("dconf"):
        backup_root.mkdir(parents=True, exist_ok=True)
        current = subprocess.run(
            ["dconf", "dump", "/"],
            check=True,
            capture_output=True,
            env=environment,
        ).stdout
        (backup_root / "dconf.ini").write_bytes(current)
        subprocess.run(
            ["dconf", "load", "/"],
            check=True,
            input=dconf_state.read_bytes(),
            env=environment,
        )

    omarchy_state_path = STATE_DIR / "omarchy.json"
    if omarchy_state_path.exists() and shutil.which("omarchy"):
        state = json.loads(omarchy_state_path.read_text(encoding="utf-8"))
        if state.get("theme"):
            subprocess.run(["omarchy", "theme", "set", state["theme"]], check=True, env=environment)
        if state.get("font"):
            subprocess.run(["omarchy", "font", "set", state["font"]], check=True, env=environment)
        if state.get("background"):
            background = home / ".local/state/omarchy/current/theme/backgrounds" / state["background"]
            if background.is_file():
                subprocess.run(
                    ["omarchy", "theme", "bg", "set", str(background)],
                    check=True,
                    env=environment,
                )
            else:
                print(f"warning: saved background is unavailable: {background}", file=sys.stderr)

    services = manifest.get("activation", {}).get("systemd_user_services", [])
    if services and shutil.which("systemctl"):
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=True, env=environment)
        for service in services:
            subprocess.run(
                ["systemctl", "--user", "enable", "--now", service],
                check=True,
                env=environment,
            )

    if shutil.which("hyprctl") and os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        subprocess.run(["hyprctl", "reload"], check=True, env=environment)
        subprocess.run(["hyprctl", "configerrors"], check=True, env=environment)


def apply(home: Path, *, dry_run: bool, should_activate: bool) -> None:
    manifest = load_manifest()
    placeholder = manifest["home_placeholder"]
    findings = scan_repository()
    if findings:
        details = "\n".join(f"  - {finding}" for finding in findings)
        raise DotfilesError(f"repository rejected by secret/state policy:\n{details}")
    if not FILES_DIR.is_dir():
        raise DotfilesError("no snapshot exists; run snapshot first")

    timestamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_root = home / ".local/state/dotfiles/backups" / timestamp
    counts = {"created": 0, "updated": 0, "unchanged": 0}

    for source in iter_tree_entries(FILES_DIR):
        relative = source.relative_to(FILES_DIR)
        target = home / relative
        if same_as_source(source, target, home, placeholder):
            counts["unchanged"] += 1
            continue
        exists = target.exists() or target.is_symlink()
        counts["updated" if exists else "created"] += 1
        action = "update" if exists else "create"
        if dry_run:
            print(f"{action}: {target}")
            continue
        if exists:
            backup_existing(target, backup_root / relative)
        install_source(source, target, home, placeholder)

    if should_activate:
        if dry_run:
            print("activate: dconf, Omarchy theme/font/background, user services, Hyprland reload")
        else:
            activate(home, manifest, backup_root)

    print(
        f"apply summary: {counts['created']} created, {counts['updated']} updated, "
        f"{counts['unchanged']} unchanged"
    )
    if not dry_run and backup_root.exists():
        print(f"backups: {backup_root}")


def verify(home: Path | None) -> None:
    load_manifest()
    if not FILES_DIR.is_dir():
        raise DotfilesError("no snapshot exists; run snapshot first")
    findings = scan_repository()
    if findings:
        details = "\n".join(f"  - {finding}" for finding in findings)
        raise DotfilesError(f"repository rejected by secret/state policy:\n{details}")

    entries = list(iter_tree_entries(FILES_DIR))
    if not entries:
        raise DotfilesError("snapshot is empty")
    if home is not None:
        manifest = load_manifest()
        placeholder = manifest["home_placeholder"]
        mismatches = [
            source.relative_to(FILES_DIR)
            for source in entries
            if not same_as_source(source, home / source.relative_to(FILES_DIR), home, placeholder)
        ]
        if mismatches:
            details = "\n".join(f"  - {path}" for path in mismatches[:20])
            extra = "" if len(mismatches) <= 20 else f"\n  - … and {len(mismatches) - 20} more"
            raise DotfilesError(f"installed tree differs from snapshot:\n{details}{extra}")
        print(f"verified {len(entries)} installed files under {home}")
    else:
        print(f"verified {len(entries)} repository files; no secrets or generated state detected")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Manage the allowlisted, secret-safe configuration snapshot in this repository.",
        epilog=(
            "Typical use: ./dotfiles.py snapshot; commit the result; on a fresh Omarchy install, "
            "run ./dotfiles.py apply --activate. Existing files are backed up before replacement."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    snapshot_parser = subparsers.add_parser("snapshot", help="refresh files/ from the current home")
    snapshot_parser.add_argument("--home", type=Path, default=Path.home())
    snapshot_parser.add_argument(
        "--no-state",
        action="store_true",
        help="preserve the existing dconf and Omarchy state instead of recapturing it",
    )

    apply_parser = subparsers.add_parser("apply", help="restore the snapshot with conflict backups")
    apply_parser.add_argument("--home", type=Path, default=Path.home())
    apply_parser.add_argument("--dry-run", action="store_true")
    apply_parser.add_argument(
        "--activate",
        action="store_true",
        help="also restore dconf/Omarchy state, enable user services, and reload Hyprland",
    )

    verify_parser = subparsers.add_parser("verify", help="scan repository safety and optionally compare a home")
    verify_parser.add_argument("--home", type=Path)
    return parser.parse_args()


def main() -> int:
    arguments = parse_args()
    try:
        if arguments.command == "snapshot":
            snapshot(arguments.home.expanduser().resolve(), capture_runtime_state=not arguments.no_state)
        elif arguments.command == "apply":
            apply(
                arguments.home.expanduser().resolve(),
                dry_run=arguments.dry_run,
                should_activate=arguments.activate,
            )
        elif arguments.command == "verify":
            home = arguments.home.expanduser().resolve() if arguments.home else None
            verify(home)
    except (DotfilesError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
