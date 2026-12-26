# OXY7 Violet Icon System v1.0

Status: approved design baseline; implementation pending.

## Design tokens

Use Lucide outline SVGs as the foundation, with 24-unit viewBox, rounded caps and joins, stroke width 1.75–2, no gradients, shadows or glow. Application icons use #A78BFA, active #8B5CF6, neutral #E5E7EB, muted #9CA3AF, success #4ADE80, warning #FBBF24, error #F87171. Application size 24–32 px, system 16–18 px, notification 24–28 px.

## Integration

Create a user-level freedesktop icon theme named OXY7-Violet with index.theme and scalable apps, actions, devices, places, status, mimetypes and categories directories. Inherit Papirus-Dark and hicolor. Track source SVGs, upstream version and applicable license notices in Git. Do not redistribute upstream assets until provenance and license are verified. Use explicit SVG stroke colors for non-symbolic icons. Map actual desktop entry Icon keys rather than guessing names. Preserve third-party branding where appropriate.

Phase 1: Fuzzel application icons and Mako semantic notification icons. Verify theme lookup and explicit notification icon paths; sender metadata may omit icons. Phase 2: Waybar and GTK/Thunar integration; Waybar text modules may require separate rendering mechanisms. Phase 3: coverage and visual QA. Keep fallback for unmapped icons. No AUR dependency, root installation or compositor restart required for initial theme deployment.

## Acceptance

Validate SVG XML, theme index, icon name mapping, license and provenance; test launcher, notification information/success/warning/error, fallback, spacing and contrast at native resolution. Do not publish private screenshots or identifiers. Keep rollback to previous user configuration. Runtime acceptance remains pending.

## Read-only discovery

```bash
echo "=== ICON THEME ==="
test -f /usr/share/icons/Papirus-Dark/index.theme && echo PAPIRUS_FALLBACK=PASS
echo "=== APPLICATION ICON KEYS ==="
grep -H '^Icon=' /usr/share/applications/*.desktop
echo "=== FUZZEL ICON OPTIONS ==="
man fuzzel.ini | col -b | grep -A 5 -E 'icon-theme|icon-size|line-height'
```

Review locally; publish only sanitized icon keys and compatibility results.
