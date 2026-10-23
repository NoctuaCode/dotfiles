# Dotfiles

This repository stores an allowlisted, secret-checked snapshot of selected files from your home directory. The helper script [`dotfiles.py`](./dotfiles.py) can refresh the snapshot, verify it, and apply it onto a machine.

## Layout

- `dotfiles.py` — command-line tool for snapshotting, verifying, and restoring.
- `dotfiles.toml` — manifest of allowed paths and excludes.
- `files/` — saved dotfiles, stored relative to `$HOME`.
- `state/` — optional runtime state such as `dconf`, Omarchy theme/font/background data, and the asusctl configuration from `/etc/asusd`.

## Requirements

- Python 3.11+.
- Optional, depending on what you restore: `dconf`, `omarchy`, `systemctl`, and `hyprctl`.

Run commands from the repository root:

```sh
cd ~/dotfiles
```

## Common workflow

### 1. Verify the repository

Before applying or committing changes, scan for denied state files and likely secrets:

```sh
./dotfiles.py verify
```

To also compare the saved snapshot with your current home directory:

```sh
./dotfiles.py verify --home ~
```

### 2. Preview an install

See what would be created or updated without changing anything:

```sh
./dotfiles.py apply --dry-run
```

### 3. Apply dotfiles

Restore files from `files/` into your home directory:

```sh
./dotfiles.py apply
```

Existing files are backed up before replacement under:

```text
~/.local/state/dotfiles/backups/<timestamp>/
```

To also restore runtime state and activate integrations, use:

```sh
./dotfiles.py apply --activate
```

`--activate` may load `state/dconf.ini`, set Omarchy theme/font/background, enable configured user services, and reload Hyprland when available.

The asusctl configuration in `state/asusd/` lives in `/etc` and is not restored automatically. To restore it:

```sh
sudo install -m 644 state/asusd/*.ron /etc/asusd/
sudo systemctl restart asusd
```

### 4. Refresh the snapshot

After changing your real dotfiles in `$HOME`, update this repository:

```sh
./dotfiles.py snapshot
```

This copies only paths listed in `dotfiles.toml` into `files/`, replaces your home path with `{{HOME}}` in text files, captures supported state into `state/`, and rejects likely secrets or generated state.

If you want to refresh files but keep the existing `state/` directory unchanged:

```sh
./dotfiles.py snapshot --no-state
```

Then verify and commit:

```sh
./dotfiles.py verify
git status
git add dotfiles.toml files state README.md
git commit -m "Update dotfiles"
```

## Editing the manifest

Add new tracked paths to `dotfiles.toml`:

- `paths` for required files/directories. A missing required path makes `snapshot` fail.
- `optional_paths` for files/directories that should be included only when they exist.
- `exclude` for glob patterns to skip caches, logs, generated files, or backups.

Only add human-authored configuration. Do not add credentials, histories, caches, databases, package payloads, or application state.

## Useful commands

```sh
./dotfiles.py --help
./dotfiles.py snapshot --help
./dotfiles.py apply --help
./dotfiles.py verify --help
```
