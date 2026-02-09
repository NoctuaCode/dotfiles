source /usr/share/cachyos-fish-config/cachyos-config.fish

# overwrite greeting
# potentially disabling fastfetch
#function fish_greeting
#    # smth smth
#end
/home/noctua/.local/bin/mise activate fish | source

# opencode
fish_add_path /home/noctua/.opencode/bin

# Bun
set -x BUN_INSTALL $HOME/.bun
set EDITOR nvim
set PATH $PATH $BUN_INSTALL/bin
set PATH $PATH $HOME/.local/bin
set PATH $PATH $HOME/.config/bin

# FZF
fzf --fish | source

# Kube
kubectl completion fish | source

set -x PATH $PATH $HOME/.cargo/bin

zoxide init fish | source

atuin init fish --disable-up-arrow | source

source $HOME/.config/fish/aliases.fish

if not set -q TMUX
    set -g TMUX tmux new-session -d -s base
    eval $TMUX
    tmux attach-session -d -t base
end
