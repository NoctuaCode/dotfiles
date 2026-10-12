-- Keep only your personal keybinding overrides here. Add new bindings or
-- unbind defaults before replacing them.

-- See current bindings and descriptions:
--   omarchy menu keybindings --print

-- To disable every Omarchy default binding, set this in
-- ~/.config/hypr/hyprland.lua before require("default.hypr.omarchy"), then add
-- only the bindings you want below:
--   omarchy_default_bindings = false

-- To disable all preinstalled app/webapp bindings, set:
--   omarchy_preinstalled_bindings = false

-- Add a new binding.
-- o.bind("SUPER + SHIFT + R", "SSH", "alacritty -e ssh your-server")

-- Change an existing binding by unbinding it first, then binding the key again.
-- This example changes SUPER+SPACE from the launcher to the Omarchy root menu.
-- hl.unbind("SUPER + SPACE")
-- o.bind("SUPER + SPACE", "Omarchy menu", "omarchy-menu toggle root")

-- Disable a default binding without replacing it.
-- hl.unbind("SUPER + SHIFT + B")

-- Swap the ChatGPT web-app and desktop-app shortcuts.
hl.unbind("SUPER + SHIFT + A")
o.bind("SUPER + SHIFT + A", "ChatGPT", { webapp = "https://chatgpt.com" })

hl.unbind("SUPER + SHIFT + ALT + A")
o.bind("SUPER + SHIFT + ALT + A", "Audio", "omarchy-shell shell toggle omarchy.audio")

-- Logitech MX Keys examples:
-- o.bind("SUPER + SHIFT + S", nil, "omarchy-capture-screenshot")
-- o.bind("SUPER + H", nil, "voxtype record toggle")
-- o.bind("SUPER + PERIOD", nil, "omarchy-shell shell toggle omarchy.emojis")

-- Keep H/J/K/L navigation in place of Omarchy's arrow-key navigation.
-- These three defaults use the same keys and must be removed before rebinding.
hl.unbind("SUPER + J") -- Toggle window split
hl.unbind("SUPER + K") -- Keybindings
hl.unbind("SUPER + L") -- Toggle workspace layout

-- Workspace movement replaces the Hardware, Lock system, and Herdr-keybindings shortcuts.
hl.unbind("SUPER + CTRL + H")
hl.unbind("SUPER + CTRL + K")
hl.unbind("SUPER + CTRL + L")

o.bind("SUPER + H", "Focus on left window", hl.dsp.focus({ direction = "l" }))
o.bind("SUPER + L", "Focus on right window", hl.dsp.focus({ direction = "r" }))
o.bind("SUPER + K", "Focus on above window", hl.dsp.focus({ direction = "u" }))
o.bind("SUPER + J", "Focus on below window", hl.dsp.focus({ direction = "d" }))
o.bind("SUPER + SHIFT + H", "Swap window to the left", hl.dsp.window.swap({ direction = "l" }))
o.bind("SUPER + SHIFT + L", "Swap window to the right", hl.dsp.window.swap({ direction = "r" }))
o.bind("SUPER + SHIFT + K", "Swap window up", hl.dsp.window.swap({ direction = "u" }))
o.bind("SUPER + SHIFT + J", "Swap window down", hl.dsp.window.swap({ direction = "d" }))
o.bind("SUPER + CTRL + H", "Move workspace to left monitor", hl.dsp.workspace.move({ monitor = "l" }))
o.bind("SUPER + CTRL + L", "Move workspace to right monitor", hl.dsp.workspace.move({ monitor = "r" }))
o.bind("SUPER + CTRL + K", "Move workspace to up monitor", hl.dsp.workspace.move({ monitor = "u" }))
o.bind("SUPER + CTRL + J", "Move workspace to down monitor", hl.dsp.workspace.move({ monitor = "d" }))

o.bind("SUPER + TAB", "Focus on next monitor", hl.dsp.focus({ monitor = "+1" }))
o.bind("SUPER + SHIFT + TAB", "Focus on previous monitor", hl.dsp.focus({ monitor = "-1" }))

-- Restored Omarchy actions on free, mnemonic shortcuts.
o.bind("SUPER + ALT + V", "Toggle window split", hl.dsp.layout("togglesplit"))
o.bind("SUPER + R", "Next preset window width", hl.dsp.layout("colresize +conf"))
o.bind("SUPER + ALT + R", "Previous preset window width", hl.dsp.layout("colresize -conf"))
o.bind("SUPER + PERIOD", "Consume window into previous scrolling column", hl.dsp.layout("consume"))
o.bind("SUPER + SHIFT + PERIOD", "Expel window into its own scrolling column", hl.dsp.layout("expel"))
o.bind("SUPER + SHIFT + ALT + K", "Keybindings", "omarchy-menu-keybindings")
o.bind("SUPER + ALT + L", "Toggle workspace layout", "omarchy-hyprland-workspace-layout-toggle")
o.bind("SUPER + SHIFT + ALT + H", "Hardware menu", "omarchy-menu toggle hardware")
o.bind("SUPER + CTRL + SHIFT + K", "Herdr keybindings", "omarchy-menu-herdr-keybindings")
o.bind("SUPER + ALT + Q", "Lock system", "omarchy-system-lock")

-- Restore Herdr even when Omarchy's preinstalled application bindings are disabled.
hl.unbind("SUPER + CTRL + RETURN")
o.bind("SUPER + CTRL + RETURN", "Herdr", { omarchy = "terminal-herdr" })

-- Application shortcut overrides.
hl.unbind("SUPER + CTRL + A") -- Audio
o.bind("SUPER + CTRL + A", "Agent", "omarchy-agent --pick")
hl.unbind("SUPER + SHIFT + CTRL + A") -- Agent
o.bind("SUPER + SHIFT + CTRL + A", "ChatGPT", { launch = "chatgpt" })
hl.unbind("SUPER + SHIFT + B")
o.bind("SUPER + B", "Browser", { omarchy = "browser" })
hl.unbind("SUPER + SHIFT + ALT + B")
o.bind("SUPER + SHIFT + B", "Browser (private)", { omarchy = "browser --private" })
hl.unbind("SUPER + ALT + RETURN") -- Tmux
hl.unbind("SUPER + ALT + K") -- Tmux keybindings
hl.unbind("SUPER + CTRL + F") -- Tiled full screen
hl.unbind("SUPER + SHIFT + ALT + F") -- File manager (cwd)
o.bind("SUPER + CTRL + F", "File manager (cwd)", { omarchy = "nautilus-cwd" })
hl.unbind("SUPER + SHIFT + ALT + M") -- Music TUI
hl.unbind("SUPER + SHIFT + ALT + E") -- New email
hl.unbind("SUPER + SHIFT + ALT + G") -- WhatsApp
hl.unbind("SUPER + SHIFT + ALT + X") -- X Post

-- Remap existing shortcuts to the native region capture actions.
hl.unbind("SUPER + SHIFT + S") -- Google Maps
hl.unbind("SUPER + SHIFT + R") -- Swap window to the right
o.bind("SUPER + SHIFT + S", "Screenshot region", "omarchy-capture-screenshot")
o.bind("SUPER + SHIFT + R", "Record region", "omarchy-capture-screenrecording")

-- Proton Pass launcher; closest available replacement for 1Password Quick Access.
o.bind("CTRL + SHIFT + SPACE", "Proton Pass", { launch = "proton-pass" })

