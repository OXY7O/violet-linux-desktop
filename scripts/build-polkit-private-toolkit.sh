#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $(id -u) != 0 ]]
command -v hyprwayland-scanner >/dev/null || { echo 'STOP: hyprwayland-scanner missing'; exit 1; }
work=$(mktemp -d "$HOME/.oxy7-polkit-toolkit.XXXXXX")
git clone --no-checkout https://github.com/hyprwm/hyprtoolkit.git "$work/source"
git -C "$work/source" checkout --detach 954ad520a378e50827e342ca25c7b5230cfe40e4
python3 - "$work/source" <<'PY'
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path, old, new, count=1):
    p=root/path
    s=p.read_text()
    if s.count(old)!=count:
        raise SystemExit("STOP: unexpected source: "+path)
    p.write_text(s.replace(old,new))
p="src/element/textbox/Textbox.cpp"
edit(p,'m_impl->bgInnerCont->setMargin(3);','m_impl->bgInnerCont->setMargin(8);')
edit(p,'->text(std::string{data.password ? "" : ""})\n                  ->color','->text(std::string{data.password ? "" : ""})\n                  ->fontFamily(std::string{"JetBrainsMono Nerd Font"})\n                  ->fontSize({CFontSize::HT_FONT_ABSOLUTE, 11.F})\n                  ->color')
edit(p,'->size({CDynamicSize::HT_SIZE_PERCENT, CDynamicSize::HT_SIZE_PERCENT, {1.F, 1.F}})\n                  ->commence();\n    eyeText->setPositionMode','->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {22.0, 22.0}})\n                  ->commence();\n    eyeText->setPositionMode')
edit("src/element/textbox/Textbox.hpp","EYE_W = 28.F","EYE_W = 36.F")
edit("src/element/button/Button.cpp","g_palette->m_colors.accent.asOkLab().l > 0.5 ? g_palette->m_colors.background : g_palette->m_colors.brightText","g_palette->m_colors.brightText",2)
PY
git -C "$work/source" diff --check
cmake -S "$work/source" -B "$work/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$work/prefix" -DCMAKE_INSTALL_LIBDIR=lib
cmake --build "$work/build" --parallel 2
cmake --install "$work/build"
test -e "$work/prefix/lib/libhyprtoolkit.so.8"
echo POLKIT_PRIVATE_TOOLKIT_BUILD=PASS
echo "Private prefix: $work/prefix"
