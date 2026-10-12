-- Learn how to configure Hyprland: https://wiki.hypr.land/Configuring/Start/

-- Omarchy's bootstrap keeps path setup out of this user config.
dofile((os.getenv("OMARCHY_PATH") or "/usr/share/omarchy") .. "/default/hypr/bootstrap.lua")

-- Disable all Omarchy default bindings. Add your own in hypr/bindings.lua.
-- omarchy_default_bindings = false
--
-- Or disable only bindings for Omarchy's preinstalled apps/web apps while
-- keeping core window-manager bindings:
-- omarchy_preinstalled_bindings = false

-- Load Omarchy defaults.
require("default.hypr.omarchy")

-- Temporarily disabled: this user override forced normal desktop GL/video decoding
-- to the AMD iGPU and overrode Omarchy's NVIDIA defaults. Leaving it commented
-- while testing DLSS/NVIDIA feature detection in games.
-- hl.env("LIBVA_DRIVER_NAME", "radeonsi")
-- hl.env("__GLX_VENDOR_LIBRARY_NAME", "mesa")

-- Put your personal overrides in these files. They're loaded after Omarchy's
-- defaults so package updates can improve the defaults without rewriting your
-- ~/.config/hypr files.
require("hypr.monitors")
require("hypr.input")
require("hypr.bindings")
require("hypr.looknfeel")
require("hypr.autostart")

-- Toggle config flags dynamically.
require("default.hypr.toggles")

-- Add any other personal Hyprland configuration below.
-- Keep the mouse inside Steam game windows (not the Steam launcher).
o.window("^steam_app_[0-9]+$", { confine_pointer = true })

-- Send applications to their dedicated workspaces by Hyprland class.
o.window("^chromium$", { workspace = "1" })
o.window("^(emacs|dev\\.zed\\.Zed)$", { workspace = "2" })
o.window("^(com\\.mitchellh\\.ghostty|foot)$", { workspace = "3" })
o.window("^(DBeaver|[dD][bB][fF]lux)$", { workspace = "4" })
o.window("^(proton-pass|Proton Pass)$", { workspace = "5" })
o.window("^(rog-control-center|steam.*)$", { workspace = "6" })
o.window("^(chatgpt|chrome-chatgpt\\.com__-Default|org\\.omarchy\\.agent|.*[Cc]odex.*)$", { workspace = "7" })
o.window("^.*[Ww]hats[Aa]pp.*$", { workspace = "8" })
o.window("^(thunderbird|eu\\.betterbird\\.Betterbird)$", { workspace = "9" })
o.window("^(chrome-mail\\.google\\.com__-Default|chrome-webmail\\.(unc|isi)\\.nc__-Default)$", { workspace = "9" })

-- Added by hyprmoncfg: its generated monitor rules load last, so nothing before this can override the applied layout.
do local path = (os.getenv("XDG_CONFIG_HOME") or os.getenv("HOME") .. "/.config") .. "/hypr/hyprmoncfg-monitors.lua"; local file = io.open(path, "r"); if file then file:close(); dofile(path) end end
