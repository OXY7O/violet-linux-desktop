-- OXY7 Violet foundation: native Hyprland Lua configuration.
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")
hl.config({
    general = {
        gaps_in = 5, gaps_out = 10, float_gaps = 10, border_size = 1,
        col = { active_border = { colors = {"rgba(555660ff)"}, angle = 0 },
                inactive_border = "rgba(383943ff)" },
        resize_on_border = true, allow_tearing = false, layout = "dwindle",
    },
    decoration = {
        rounding = 6, active_opacity = 1.0, inactive_opacity = 1.0,
        shadow = { enabled = false }, blur = { enabled = false },
    },
    animations = { enabled = false },
    dwindle = { preserve_split = true },
    misc = { force_default_wallpaper = 0, disable_hyprland_logo = true, disable_splash_rendering = true },
    ecosystem = { no_update_news = true },
    input = { kb_layout = "us", follow_mouse = 1, sensitivity = 0,
              touchpad = { natural_scroll = false } },
})
local mod = "SUPER"
hl.bind(mod .. " + Return", hl.dsp.exec_cmd("kitty"))
hl.bind(mod .. " + Q", hl.dsp.window.close())
hl.bind(mod .. " + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mod .. " + SHIFT + E", hl.dsp.exec_cmd("hyprctl dispatch 'hl.dsp.exit()'"))
for _, direction in ipairs({"left", "right", "up", "down"}) do
    hl.bind(mod .. " + " .. direction, hl.dsp.focus({ direction = direction }))
end
-- 1 General; 2 Development; 3 Infrastructure; 4 Observability;
-- 5 Workspace; 6 Communication; 7 Sandbox.
for i = 1, 7 do
    hl.bind(mod .. " + " .. i, hl.dsp.focus({ workspace = i }))
    hl.bind(mod .. " + SHIFT + " .. i, hl.dsp.window.move({ workspace = i }))
end
hl.bind(mod .. " + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind(mod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

hl.bind(mod .. " + Space", hl.dsp.exec_cmd("fuzzel"))
hl.bind(mod .. " + E", hl.dsp.exec_cmd("nautilus --new-window"))

-- Nautilus candidate: floating geometry on initial map.
hl.window_rule({
    name = "oxy7-nautilus-floating",
    match = { class = "^org[.]gnome[.]Nautilus$" },
    float = true,
    size = "1000 620",
    center = true,
    border_size = 1,
    border_color = "rgba(383943ff) rgba(383943ff)",
    rounding = 8,
})

-- Violet System Settings: supported floating geometry.
hl.window_rule({
    name = "violet-system-settings",
    match = {
        class = "^org[.]oxy7[.]VioletSystemSettings$",
        title = "^Violet System Settings$",
    },
    float = true,
    center = true,
    size = "850 620",
    min_size = "640 480",
})

hl.bind(mod .. " + L", hl.dsp.exec_cmd("hyprlock --grace 0"))

-- OXY7 multimedia keys
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("$HOME/.local/lib/oxy7/multimedia-osd.sh volume-up"), { locked = true, repeating = true })
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("$HOME/.local/lib/oxy7/multimedia-osd.sh volume-down"), { locked = true, repeating = true })
hl.bind("XF86AudioMute", hl.dsp.exec_cmd("$HOME/.local/lib/oxy7/multimedia-osd.sh speaker-mute"), { locked = true })
hl.bind("XF86AudioMicMute", hl.dsp.exec_cmd("$HOME/.local/lib/oxy7/multimedia-osd.sh mic-mute"))
hl.bind("XF86MonBrightnessUp", hl.dsp.exec_cmd("$HOME/.local/lib/oxy7/multimedia-osd.sh brightness-up"), { locked = true, repeating = true })
hl.bind("XF86MonBrightnessDown", hl.dsp.exec_cmd("$HOME/.local/lib/oxy7/multimedia-osd.sh brightness-down"), { locked = true, repeating = true })
