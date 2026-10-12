# If not running interactively, don't do anything
[[ $- != *i* ]] && return

# Load zsh options, keybindings, and completion
[[ -f /usr/share/omarchy-zsh/shell/zoptions ]] && source /usr/share/omarchy-zsh/shell/zoptions

# Load shared shell configuration (aliases, functions, environment, tool init)
[[ -f /usr/share/omarchy-zsh/shell/all ]] && source /usr/share/omarchy-zsh/shell/all

# Add your own customizations below

# Make an alias for invoking commands you use constantly
# alias p='python'
# alias cx="claude --permission-mode=plan --allow-dangerously-skip-permissions"
alias zed='zeditor'
alias k='kubectl'
alias kg='kubectl get'
alias kd='kubectl describe'
alias kl='kubectl logs'
alias ks='kubens'
alias kx='kubectx'
alias krew='kubectl-krew'
alias h='helm'

if command -v wt >/dev/null 2>&1; then eval "$(command wt config shell init zsh)"; fi

fpath+=('{{HOME}}/.local/share/zsh/site-functions')
autoload -Uz compinit && compinit

# The next line updates PATH for the Google Cloud SDK.
if [ -f '{{HOME}}/Downloads/google-cloud-sdk/path.zsh.inc' ]; then . '{{HOME}}/Downloads/google-cloud-sdk/path.zsh.inc'; fi

# The next line enables shell command completion for gcloud.
if [ -f '{{HOME}}/Downloads/google-cloud-sdk/completion.zsh.inc' ]; then . '{{HOME}}/Downloads/google-cloud-sdk/completion.zsh.inc'; fi

export SSH_AUTH_SOCK={{HOME}}/.ssh/proton-pass-ssh-agent.sock
export PATH="${KREW_ROOT:-$HOME/.krew}/bin:$PATH"
