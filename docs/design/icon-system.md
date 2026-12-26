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

## Phase 1 deployment

Ten SVG assets with pinned upstream provenance and license. Warning is a locally adapted triangle. GPS absolute paths and symbolic system icons remain unchanged. Close Fuzzel before preview. Run as ordinary user:

```bash
cd "$HOME/violet-linux-desktop"
git pull --ff-only
fuzzel --check-config --config="$PWD/configs/fuzzel/fuzzel.ini"
mkdir -p "$HOME/.local/share/icons"
cp -a assets/icons/OXY7-Violet "$HOME/.local/share/icons/"
install -Dm600 "$HOME/.config/fuzzel/fuzzel.ini" "$HOME/.local/state/oxy7/backups/$(date +%Y%m%d-%H%M%S)/fuzzel/fuzzel.ini"
install -Dm644 configs/fuzzel/fuzzel.ini "$HOME/.config/fuzzel/fuzzel.ini"
notify-send -i "$HOME/.local/share/icons/OXY7-Violet/scalable/status/dialog-information.svg" "OXY7 Violet" "Icon preview"
```

Mako automatic icon lookup remains pending; explicit SVG notification paths are used for preview. Runtime QA pending.

## Compact visual refinement

Initial screenshot confirmed custom launcher and explicit notification icons. Launcher rows were oversized; reduce font and line height, and reduce notification icon size and separate outer margin from per-item margin. Actual rendered icon dimensions depend on Fuzzel scaling and must be visually checked. Keep SVG geometry unchanged for this iteration. Back up deployed configs, validate Fuzzel, install both files, reload Mako and reopen Fuzzel. No compositor restart. GPS absolute icon and automatic notification lookup remain pending.

## Precision refinement

Run `bash scripts/deploy-violet-icons.sh` from the repository as the desktop user. The script validates SVG XML and Fuzzel, backs up existing files, generates local desktop overrides from installed entries, and renders the Mako icon root token to an absolute path. Application icons use a 1.75 stroke and optical inset; notification SVGs remain unchanged. Close and reopen Fuzzel. Test named icons with `notify-send -i dialog-success Success 'Named icon lookup'`. Runtime visual acceptance pending. Existing local desktop overrides are preserved except for the first Icon key. No system files changed.

## Notification typography and lookup correction

Named SVG lookup did not resolve the custom theme in visual QA. Generate 24 px PNG variants locally using rsvg-convert, including unique oxy7-dialog-* names, and search the generated status directory before fallback. Named lookup must be verified on the running daemon; explicit PNG paths remain a diagnostic fallback. Use Pango markup for 11 pt semibold summary and 9 pt muted body, 12 px nominal inter-item spacing and increased outer margins. Official OXY7 brand mark is to reference KAORI visual identity; source asset and reuse permission must be verified before incorporation. No brand asset is included in this change.

## Compact typography follow-up

User accepted notification appearance and requested a smaller launcher. Use Inter 9 pt, line-height 18, horizontal padding 12, vertical padding 8 and inner padding 6. Retain width 36 characters and eight rows. Validate long labels and actual rendering at native resolution before accepting. Notification configuration unchanged.

## User visual acceptance

User accepted the compact launcher and notification appearance for the current desktop baseline. No further cosmetic iteration required before desktop integration. Acceptance is user-reported, not automated runtime certification.
