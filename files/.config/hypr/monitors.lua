local omarchy_gdk_scale = 1
local omarchy_monitor_scale = 1.25

hl.env("GDK_SCALE", tostring(omarchy_gdk_scale))
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = omarchy_monitor_scale })

-- Configure a specific monitor.
hl.monitor({ output = "desc:Samsung Display Corp. ATNA40CU05-0", mode = "2880x1800@120.00000", position = "0x0", scale = omarchy_monitor_scale})
