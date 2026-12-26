# OXY7 Violet Desktop Shell

## Design direction

Operator approved native panel architecture and requested familiar macOS/GNOME-style top navigation. Proposed layout: OXY7 system menu and seven workspaces on left, date/calendar in center, tray and connectivity/audio/battery/Quick Settings and clock on right. Keep Inter, Lucide, Title Case, neutral charcoal and Violet accent. Moving CPU/RAM to a system monitor is a proposal, not an accepted removal.

## Quick Settings

GTK4/libnm candidate, optional layer-shell integration. Wi-Fi detail panel, Bluetooth, audio, brightness, battery and power settings. Night Light and power profile controls are future capabilities, not implemented. Use native services and authorization; no custom privileged backend, no credential logging, no policy weakening. Build read-only preview first; preserve existing Waybar and SSH connectivity. Secret agent and keyring lifecycle require separate design and testing. Verify layer-shell protocol from graphical session, not SSH defaults.

## Acceptance

Visual review before persistent deployment; keyboard navigation, Escape, focus, single instance, scaling, resource usage, native authorization, secret handling and recovery. No network mutation during preview.

## Top bar preview v1

Operator runtime discovery passed GTK4, GTK4 Layer Shell, Python GObject and libnm imports; layer-shell v5 advertised; zero failed units. Temporary Waybar preview retains logo launcher, seven workspaces and tray; date centered; Bluetooth, Wi-Fi, audio, battery, Quick Settings placeholder and clock on right. CPU/RAM and window title temporarily omitted for visual comparison only. Existing config restored after 120 seconds or interrupt; backup retained. Quick Settings placeholder is intentionally not functional yet. Graphical NetworkManager permissions remain pending. No network changes.

## Preview v2 refinement

Operator screenshot confirms top bar renders; hover treatment requires refinement. Quick Settings default transparent, neutral hover, Violet reserved for active state; placeholder tooltip disabled and battery spacing increased. Operator reported brightness-down regression; investigate graphical helper and actual backlight state before permanent deployment. No permission changes or network mutations.

## Quick Settings read-only prototype

Top bar v2 screenshot reviewed positively for layout and default state; hover remains unverified. Operator requested continuation. GTK4 layer-shell panel reads live NetworkManager, BlueZ, battery, volume and brightness state. No toggles, credentials, power actions or network mutations. Escape and close button dismiss; application activation toggles existing window. Preview only, no permanent Waybar changes. Runtime and visual acceptance pending. Polling and synchronous subprocess latency require review before production.

## Layer shell positioning remediation

Operator screenshot shows live data rendering but a tiled xdg window instead of the intended overlay. Candidate remediation preloads GTK4 layer shell before Python/GI initialization, explicitly selects Wayland, checks protocol support before creating the window and sets a distinct namespace. Runtime verification pending; exact initialization failure not yet proven. No compositor window-rule workaround or network changes.

## Quick Settings preview v2 visual refinement

Operator screenshot confirms compact top-right overlay and live status rendering after preload remediation. Layer namespace readback remains pending. Reduce top margin from 46 to 8 logical pixels to account for observed Waybar gap; exact geometry to verify. Highlight powered Bluetooth, normalize tile icon size and remove progress bar theme borders. Battery icon is a generic full-battery preview glyph, not dynamic yet. No controls or persistent deployment added.

## Close button refinement

Combined preview screenshot shows compact panel with corrected spacing and active states. Operator reports close glyph insufficiently visible. Replace text glyph with native 16px symbolic icon, minimum 28px target, neutral hover, keyboard focus outline and accessible label. Runtime acceptance pending.

Close button v3 visual rejected by operator: insufficient differentiation. Increase symbolic icon to 22px, explicit 32px target and permanent neutral background with Violet hover. Runtime review pending.

## Functional preview

Operator accepted v4 close button appearance. Add debounced volume and brightness sliders, native commands, 0–100% volume and 5–100% brightness, blocked callbacks during readback and cleanup of pending writes on close. Network tiles remain read-only. Runtime validation pending; synchronous command latency and polling remain prototype limitations. No permanent deployment.

## Waybar integration preview

Operator confirmed functional Quick Settings 7/7 PASS. Wire the temporary top bar button to the existing single-instance GTK application activation toggle; poll session bus ownership for active styling. Preview restoration attempts to close the running panel. Runtime toggle, active state and restoration pending. Repository checkout path follows existing local deployment convention. Outside-click dismissal and lock lifecycle remain pending; no network mutation or permanent deployment.

## Responsiveness investigation

Operator reports perceptible hover/click/open delay. Disable CSS transition on Quick Settings indicator for isolated comparison. Measure cold activation and initial refresh before introducing resident lifecycle. Bus ownership polling is not a visibility event; production should use explicit visibility state and a resident session-scoped process with lock/logout cleanup. Target warm activation under 150 ms, not yet measured. No permanent deployment.

## Resident preview

Operator reports delay persists after CSS-only change. Prewarm a temporary session-bound GTK application, retain the window and toggle visibility through D-Bus without spawning Python on click. Visibility marker replaces bus ownership for active styling; Waybar still polls once per second. Stop transient service and remove marker on preview restoration. Existing polling and synchronous refresh remain limitations; animation and lock lifecycle not yet implemented. Runtime acceptance pending.

## Visibility-driven indicator refresh

Operator reports panel appears on click but indicator background lags. Replace one-second custom module polling with Waybar signal 12, emitted after visibility marker update. Disable redundant click-triggered refresh and explicitly disable transitions for all indicator states. Signal delivery and actual pointer hover latency remain unverified; no changes to panel layout or controls. Preview only.

## Responsiveness acceptance

Operator confirmed v7 feels smooth after visibility-driven Waybar refresh. Subjective responsiveness accepted; numerical latency and resource usage not measured. Preserve resident architecture and signal-based indicator updates. Next: outside dismissal, lock/logout lifecycle and preview restoration verification before persistent deployment. No further animation changes required at this stage.
