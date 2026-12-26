#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $(id -u) != 0 ]]
work=$(mktemp -d "$HOME/.oxy7-polkit-candidate.XXXXXX")
echo "Workspace: $work"
git clone --no-checkout https://github.com/hyprwm/hyprpolkitagent.git "$work/source"
git -C "$work/source" checkout --detach 0e4492994e211b9af9365f16a9fda35d32e106bb
python3 - "$work/source/src/ui/Dialog.cpp" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text()
def replace(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit("STOP: unexpected upstream source")
    s = s.replace(old, new)
replace('#include <hyprtoolkit/element/Rectangle.hpp>', '#include <hyprtoolkit/element/Rectangle.hpp>\n#include <hyprtoolkit/element/Image.hpp>')
replace('cfg.passwordFieldWidth, 36.0', 'cfg.passwordFieldWidth, 44.0')
replace('auto outer = CColumnLayoutBuilder::begin()->size({CDynamicSize::HT_SIZE_PERCENT, CDynamicSize::HT_SIZE_AUTO, {0.88F, 0.0F}})->gap(12)', 'auto outer = CColumnLayoutBuilder::begin()->size({CDynamicSize::HT_SIZE_PERCENT, CDynamicSize::HT_SIZE_AUTO, {0.88F, 0.0F}})->gap(10)')
replace('wrap->addChild(CTextBuilder::begin()\n                           ->text(std::string{"Authentication Required"})', '''const std::string shield = R"svg(<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#A78BFA" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4 6v6c0 5 4 8 8 10 4-2 8-5 8-10V6Z"/><path d="m8 12 3 3 5-6"/></svg>)svg";
        wrap->addChild(CImageBuilder::begin()
                           ->data(std::vector<uint8_t>(shield.begin(), shield.end()))
                           ->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {32.0, 32.0}})
                           ->commence());
        wrap->addChild(CTextBuilder::begin()
                           ->text(std::string{"Authentication Required"})''')
replace('->label(std::string{"Cancel"})->noBorder(true)->noBg(true)', '->label(std::string{"Cancel"})->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {120.0, 38.0}})')
replace('->label(std::string{"Authenticate"})\n                           ->enabled(false)', '->label(std::string{"Authenticate"})\n                           ->accent(true)\n                           ->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {160.0, 38.0}})\n                           ->enabled(false)')
p.write_text(s)
PY
[[ $(git -C "$work/source" diff --name-only) == src/ui/Dialog.cpp ]]
git -C "$work/source" diff --check
git -C "$work/source" diff
cmake -S "$work/source" -B "$work/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/build" --parallel 2
test -x "$work/build/hyprpolkitagent"
systemctl --user is-active hyprpolkitagent.service
echo "POLKIT_VIOLET_BUILD=PASS"
echo "Candidate: $work/build/hyprpolkitagent"
