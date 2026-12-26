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
edit("src/element/textbox/Textbox.hpp",'#include <hyprtoolkit/element/Textbox.hpp>','#include <hyprtoolkit/element/Textbox.hpp>\n#include <hyprtoolkit/element/Image.hpp>')
edit("src/element/textbox/Textbox.hpp",'SP<CTextElement>                   eyeText;','SP<CImageElement>                  eyeText;')
edit(p,'#include <hyprtoolkit/element/Null.hpp>','#include <hyprtoolkit/element/Null.hpp>\n#include <hyprtoolkit/element/Image.hpp>')
edit(p,'''        m_impl->eyeText
            ->rebuild() //
            ->color([hover = IN_EYE] { return hover ? g_palette->m_colors.text : g_palette->m_colors.text.darken(0.4F); })
            ->commence();''','        m_impl->updateEyeSymbol();')
edit(p,'''        m_impl->eyeText
            ->rebuild() //
            ->color([] { return g_palette->m_colors.text.darken(0.4F); })
            ->commence();''','        m_impl->updateEyeSymbol();')
edit(p,'''void STextboxImpl::updateEyeSymbol() {
    if (!eyeText)
        return;
    eyeText->rebuild()->text(std::string{data.password ? "" : ""})->commence();
}''','''static std::vector<uint8_t> oxy7EyeSvg(bool masked, bool hover) {
    const std::string color = hover ? "#E5E7EB" : "#A9AAB5";
    const std::string shape = masked
        ? R"svg(<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>)svg"
        : R"svg(<path d="M3 3l18 18M10.6 5.1A11 11 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3 3.8M6 6.7C3.4 8.8 2 12 2 12s3.6 7 10 7a10 10 0 0 0 4.3-1M10 10a3 3 0 0 0 4 4"/>)svg";
    const std::string svg = "<svg xmlns=\\"http://www.w3.org/2000/svg\\" width=\\"24\\" height=\\"24\\" viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"" + color + "\\" stroke-width=\\"1.75\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\">" + shape + "</svg>";
    return {svg.begin(), svg.end()};
}

void STextboxImpl::updateEyeSymbol() {
    if (!eyeText)
        return;
    eyeText->rebuild()->data(oxy7EyeSvg(data.password, eyeHover))->commence();
}''')
edit(p,'''    eyeText = CTextBuilder::begin()
                  ->text(std::string{data.password ? "" : ""})
                  ->color([] { return g_palette->m_colors.text.darken(0.4F); })
                  ->size({CDynamicSize::HT_SIZE_PERCENT, CDynamicSize::HT_SIZE_PERCENT, {1.F, 1.F}})
                  ->commence();''','''    eyeText = CImageBuilder::begin()
                  ->data(oxy7EyeSvg(data.password, eyeHover))
                  ->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {16.F, 16.F}})
                  ->commence();''')
edit("src/element/textbox/Textbox.hpp","EYE_W = 28.F","EYE_W = 36.F")
edit("src/element/button/Button.cpp","g_palette->m_colors.accent.asOkLab().l > 0.5 ? g_palette->m_colors.background : g_palette->m_colors.brightText","g_palette->m_colors.brightText",2)
PY
git -C "$work/source" diff --check
cmake -S "$work/source" -B "$work/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$work/prefix" -DCMAKE_INSTALL_LIBDIR=lib
cmake --build "$work/build" --parallel 2
cmake --install "$work/build"
test -e "$work/prefix/lib/libhyprtoolkit.so.8"
echo POLKIT_SVG_TOOLKIT_BUILD=PASS
echo "Private prefix: $work/prefix"
