source /usr/share/cachyos-fish-config/cachyos-config.fish

alias ls lsd
alias l 'lsd -l'
alias la 'lsd -la'
alias lsa 'lsd -a'
alias lt 'lsd --tree'
alias lta 'lt -a'
alias ff "fzf --preview 'batcat --style=numbers --color=always {}'"
alias fd fdfind
alias g git
alias d docker
alias r rails
alias lzg lazygit
alias lzd lazydocker
alias ga 'git add .'
alias gap 'git add -p'
alias gc 'git checkout'
alias gcad 'git commit -a --amend'
alias gcam 'git commit -a -m'
alias gcm 'git commit -m'
alias gs 'git status'
alias gl 'git logs'
alias gwa 'git worktree add'
alias gwd 'git worktree remove'
alias gwl 'git worktree list'
alias k kubectl
alias kp 'kubectl get pods'
alias kdp 'kubectl describ pods'
alias ks 'kubectl get services'
alias kl 'kubectl logs pods'
alias kc 'kubectl config'
alias kcb 'kubectl config use bureau'
alias cat bat
alias h helm
alias zed zeditor

set -x PATH $PATH $HOME/.local/bin
set -gx PATH $PATH $HOME/.krew/bin
mise activate fish | source
zoxide init fish | source
atuin init fish --disable-up-arrow | source
# starship init fish | source

set -gx EDITOR nvim
set -gx BROWSER google-chrome-unstable
