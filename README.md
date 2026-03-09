# Dotfiles

Personal dotfiles configuration for Linux systems.

## Quick Start

1. **Clone this repository:**
   ```bash
   git clone <your-repo-url> ~/dotfiles
   cd ~/dotfiles
   ```

2. **Run the installation script:**
   ```bash
   chmod +x install.sh setup.sh
   ./install.sh
   ./setup.sh
   ```

## What's Included

### Package Managers
- **APT packages** - Listed in `apt_apps`
- **Snap packages** - Listed in `snap_apps`  
- **Homebrew packages** - Listed in `brew_apps`

### Configuration Files
- **Fish shell** - Complete Fish configuration with plugins
- **Neovim** - LazyVim-based configuration
- **Hyprland** - Window manager configuration
- **Alacritty** - Terminal emulator configuration
- **Starship** - Cross-shell prompt
- **Tmux** - Terminal multiplexer
- **Mise** - Development environment manager
- **Nushell** - Modern shell configuration

## Installation Process

### `install.sh`
Installs system packages and applications:
1. Updates APT package lists
2. Installs Homebrew for Linux (if not already installed)
3. Installs packages from `apt_apps`, `snap_apps`, and `brew_apps`

### `setup.sh`
Sets up configuration files and symlinks:
1. Creates symlinks for all config directories in `~/.config/`
2. Replicates `local/` folder contents to `~/.local/`
3. Sets up VS Code and Cursor configurations
4. Adds Homebrew to Fish shell PATH

## Package Lists

### `apt_apps`
System packages installed via APT package manager.

### `snap_apps`
Snap packages installed via Snap package manager.

### `brew_apps`
Homebrew packages installed via Homebrew package manager for Linux.

## Requirements

- Ubuntu/Debian-based Linux distribution
- `sudo` access for package installation
- Internet connection for downloading packages

## Homebrew on Linux

This setup includes Homebrew for Linux installation. Homebrew will be installed to `/home/linuxbrew/.linuxbrew/` and automatically added to your shell PATH.

## Customization

- Add packages to the respective `*_apps` files
- Modify configuration files in the `config/` directory
- Add local binaries to the `local/bin/` directory

## Notes

- The installation scripts are idempotent - they can be run multiple times safely
- Existing configurations will be backed up before creating symlinks
- Fish shell configuration will be automatically updated to include Homebrew