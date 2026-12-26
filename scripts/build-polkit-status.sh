#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $(id -u) != 0 ]]
work=$(mktemp -d "$HOME/.oxy7-polkit-status.XXXXXX")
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

# Canonical layout: retain native input and authentication callbacks.
s = s.replace('HT_POSITION_FLAG_HCENTER', 'HT_POSITION_FLAG_LEFT')
replace('->minSize({460.0, targetHeight})', '->minSize({600.0, targetHeight})')
replace('->maxSize({600.0, targetHeight})', '->maxSize({760.0, targetHeight})')
replace('->preferredSize({(double)cfg.windowWidth, targetHeight})', '->preferredSize({640.0, targetHeight + 0.0})')
replace('const double targetHeight    = (double)cfg.windowHeight + extraForDetails;', 'const double targetHeight    = (double)cfg.windowHeight + 60.0 + extraForDetails;')
replace('cfg.passwordFieldWidth, 44.0', '520.0, 44.0')
replace('wrap->addChild(CTextBuilder::begin()\n                           ->text(std::string{"Authentication Required"})', 'auto heading = CColumnLayoutBuilder::begin()->gap(4)->commence();\n        heading->addChild(CTextBuilder::begin()\n                           ->text(std::string{"Authentication Required"})')
replace('outer->addChild(wrap);\n    }\n\n    {\n        auto wrap = CRowLayoutBuilder::begin()->commence();\n        wrap->setPositionMode(IElement::HT_POSITION_ABSOLUTE);\n        wrap->setPositionFlag(IElement::HT_POSITION_FLAG_LEFT, true);\n\n        if (m_req.identities.size()', '''heading->addChild(CTextBuilder::begin()->text(std::string{"Authentication is required to continue."})->fontSize({CFontSize::HT_FONT_SMALL})->commence());
        wrap->addChild(heading);
        outer->addChild(wrap);
        outer->addChild(CRectangleBuilder::begin()->color([] { return CHyprColor{0.22F,0.22F,0.26F,1.F}; })->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {520.0,1.0}})->commence());
    }

    {
        auto wrap = CRowLayoutBuilder::begin()->commence();
        wrap->setPositionMode(IElement::HT_POSITION_ABSOLUTE);
        wrap->setPositionFlag(IElement::HT_POSITION_FLAG_LEFT, true);

        if (m_req.identities.size()''')
replace('msg = "Allow this action?";', 'msg = "Requested action";')
replace('->color([] { return g_pAgent->backend()->getPalette()->m_colors.alternateBase; })\n                       ->rounding', '->color([] { return g_pAgent->backend()->getPalette()->m_colors.base; })\n                       ->rounding')
replace('auto inner = CRowLayoutBuilder::begin()->gap(0)->commence();', 'auto inner = CRowLayoutBuilder::begin()->gap(0)->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_AUTO, {496.0,0.0}})->commence();')
replace('auto btnRow = CRowLayoutBuilder::begin()->gap(10)->commence();', 'auto footer = CRowLayoutBuilder::begin()->gap(10)->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_AUTO, {520.0,0.0}})->commence();\n        auto btnRow = CRowLayoutBuilder::begin()->gap(8)->commence();')
replace('btnRow->setMargin(8);', 'btnRow->setMargin(0);')
replace('outer->addChild(btnRow);', 'auto spacer = CRowLayoutBuilder::begin()->commence();\n        spacer->setGrow(true, false);\n        footer->addChild(spacer);\n        footer->addChild(btnRow);\n        outer->addChild(footer);')

# Details remain a separate row for this candidate; preserve expansion behavior.

replace('640.0, targetHeight + 0.0','520.0, targetHeight')
replace('600.0, targetHeight','520.0, targetHeight')
replace('760.0, targetHeight','520.0, targetHeight')
replace('(double)cfg.windowHeight + 60.0 + extraForDetails','380.0 + extraForDetails')
replace('520.0, 44.0','460.0, 40.0')
s = s.replace('{520.0,1.0}', '{460.0,1.0}').replace('{520.0,0.0}', '{460.0,0.0}').replace('{496.0,0.0}', '{460.0,0.0}')
replace('inner->setMargin(12);','inner->setMargin(0);')
replace('->gap(10)->commence();\n    outer->setMargin(20);','->gap(8)->align(HT_LAYOUT_ALIGN_START)->commence();\n    outer->setMargin(0);')
replace('{0.88F, 0.0F}', '{0.885F, 0.0F}')
replace('auto heading = CColumnLayoutBuilder::begin()->gap(4)', 'auto heading = CColumnLayoutBuilder::begin()->align(HT_LAYOUT_ALIGN_START)->gap(4)')
replace('auto btnRow = CRowLayoutBuilder::begin()->gap(8)->commence();','auto btnRow = CRowLayoutBuilder::begin()->gap(8)->commence();')
replace('    {\n        auto footer =', '    auto footer =')
replace('->commence();\n        auto btnRow = CRowLayoutBuilder::begin()->gap(8)', '->commence();\n    {\n        auto btnRow = CRowLayoutBuilder::begin()->gap(8)')
replace('outer->addChild(detailsWrap);','footer->insertChild(detailsWrap, 0);')
replace('{120.0, 38.0}', '{82.0, 34.0}')
replace('{160.0, 38.0}', '{120.0, 34.0}')
# Native eye glyph is clipped; disable optional reveal rather than change masking logic.
replace('->eyeIcon(true)', '->eyeIcon(false)')

# Explicit geometry rather than content-derived command height.
replace('{32.0, 32.0}', '{36.0, 36.0}')
replace('viewBox="0 0 24 24" fill="none"', 'viewBox="0 0 36 36" fill="none"')
replace('<path d="M12 3', '<rect x="0" y="0" width="36" height="36" rx="7" fill="#302443" stroke="none"/><g transform="translate(6 6)"><path d="M12 3')
replace('m8 12 3 3 5-6"/></svg>', 'm8 12 3 3 5-6"/></g></svg>')
replace('const std::string shield =', 'wrap->rebuild()->gap(12)->commence();\n        const std::string shield =')
replace('CFontSize::HT_FONT_H2', 'CFontSize::HT_FONT_ABSOLUTE, 12.F')
replace('CFontSize::HT_FONT_H3', 'CFontSize::HT_FONT_ABSOLUTE, 10.F')
replace('auto inner = CRowLayoutBuilder::begin()->gap(0)->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_AUTO, {460.0,0.0}})', 'auto inner = CRowLayoutBuilder::begin()->gap(4)->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {436.0,40.0}})')
replace('inner->setMargin(0);','inner->setPositionMode(IElement::HT_POSITION_ABSOLUTE);\n        inner->setPositionFlag(IElement::HT_POSITION_FLAG_CENTER, true);')
replace('->size(CDynamicSize{CDynamicSize::HT_SIZE_AUTO, CDynamicSize::HT_SIZE_AUTO, {}})\n                       ->commence();','->borderThickness(1)\n                       ->borderColor([] { return CHyprColor{0.22F,0.22F,0.26F,1.F}; })\n                       ->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {460.0,40.0}})\n                       ->commence();')
replace('auto detailsCol = CColumnLayoutBuilder::begin()->gap(4)->commence();','auto detailsCol = CColumnLayoutBuilder::begin()->align(HT_LAYOUT_ALIGN_START)->gap(6)->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_AUTO, {436.0,0.0}})->commence();')
replace('->color([] { return g_pAgent->backend()->getPalette()->m_colors.alternateBase; })\n                              ->rounding','->color([] { return g_pAgent->backend()->getPalette()->m_colors.base; })\n                              ->borderThickness(1)\n                              ->borderColor([] { return CHyprColor{0.22F,0.22F,0.26F,1.F}; })\n                              ->rounding')
replace('auto rowWrap = CRowLayoutBuilder::begin()->commence();','auto rowWrap = CColumnLayoutBuilder::begin()->align(HT_LAYOUT_ALIGN_START)->gap(2)->commence();')
replace('->text(key + ": " + val)','->text(std::string{key})')
replace('detailsCol->addChild(rowWrap);','rowWrap->addChild(CTextBuilder::begin()->text(std::string{val})->fontSize({CFontSize::HT_FONT_SMALL})->clampSize({436.0,-1.0})->commence());\n            detailsCol->addChild(rowWrap);')
replace('380.0 + extraForDetails','350.0 + extraForDetails + detailRows * 24.0')

replace('msg = "Requested action";','msg = "Requested Action";')
replace('std::string{"Show details"}','std::string{"Show Details"}')
replace('"Hide details" : "Show details"','"Hide Details" : "Show Details"')
replace('m_infoLabel     = CTextBuilder::begin()->text(std::string{""})->color([] { return g_pAgent->backend()->getPalette()->m_colors.text.darken(0.4); })','m_infoLabel     = CTextBuilder::begin()->text(std::string{""})->fontSize({CFontSize::HT_FONT_SMALL})->color([] { return CHyprColor{0.98F,0.75F,0.30F,1.F}; })')
replace('->size(CDynamicSize{CDynamicSize::HT_SIZE_AUTO, CDynamicSize::HT_SIZE_AUTO, {}})\n                              ->commence();','->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_AUTO, {460.0,0.0}})\n                              ->commence();')
replace('detailsCol->setMargin(12);','detailsCol->setMargin(12);\n        detailsCol->setPositionMode(IElement::HT_POSITION_ABSOLUTE);\n        detailsCol->setPositionFlag(IElement::HT_POSITION_FLAG_HCENTER, true);')

replace('if (m_infoLabel)\n        m_infoLabel->setText(std::string{text});', '''if (m_infoLabel) {
        std::string display = text;
        if (display.size() > 2 && display.front() == '(' && display.back() == ')' &&
            display.find("left to unlock") != std::string::npos)
            display = display.substr(1, display.size() - 2);
        m_infoLabel->setText(std::move(display));
    }''')
replace('auto makeWrap = [](CSharedPointer<CTextElement> label) {', '''auto makeWrap = [](CSharedPointer<CTextElement> label, const std::string& glyph, const std::string& color) {
            const std::string svg = "<svg xmlns=\\"http://www.w3.org/2000/svg\\" viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"" + color + "\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\">" + glyph + "</svg>";''')
replace('auto w = CRowLayoutBuilder::begin()->commence();','auto w = CRowLayoutBuilder::begin()->gap(8)->commence();')
replace('w->addChild(label);','''w->addChild(CImageBuilder::begin()
                ->data(std::vector<uint8_t>(svg.begin(), svg.end()))
                ->size({CDynamicSize::HT_SIZE_ABSOLUTE, CDynamicSize::HT_SIZE_ABSOLUTE, {14.0,14.0}})
                ->commence());
            w->addChild(label);''')
replace('makeWrap(m_capsLockLabel);','makeWrap(m_capsLockLabel, R"svg(<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M6 9h.01M10 9h.01M14 9h.01M18 9h.01M6 13h.01M10 13h.01M14 13h.01M18 13h.01M8 16h8"/>)svg", "#FBBF24");')
replace('makeWrap(m_errorLabel);','makeWrap(m_errorLabel, R"svg(<circle cx="12" cy="12" r="9"/><path d="M12 7v6m0 4h.01"/>)svg", "#F87171");')
replace('makeWrap(m_infoLabel);','makeWrap(m_infoLabel, R"svg(<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>)svg", "#FBBF24");')
# Replace the information icon dynamically using a second native image in the same row.
replace('m_infoLabel->setText(std::move(display));','''m_infoLabel->setText(std::move(display));
        const bool lockout = text.find("left to unlock") != std::string::npos;
        const std::string color = lockout ? "#FBBF24" : "#A78BFA";
        const std::string path = lockout ? "<path d=\\"M12 7v5l3 2\\"/>" : "<path d=\\"M12 11v5m0-9h.01\\"/>";
        const std::string svg = "<svg xmlns=\\"http://www.w3.org/2000/svg\\" viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"" + color + "\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\"><circle cx=\\"12\\" cy=\\"12\\" r=\\"9\\"/>" + path + "</svg>";
        m_infoLabel->rebuild()->color([lockout] { return lockout ? CHyprColor{0.98F,0.75F,0.30F,1.F} : CHyprColor{0.65F,0.55F,0.98F,1.F}; })->commence();
        if (m_infoWrap) {
            m_infoWrap->clearChildren();
            m_infoWrap->addChild(CImageBuilder::begin()->data(std::vector<uint8_t>(svg.begin(),svg.end()))->size({CDynamicSize::HT_SIZE_ABSOLUTE,CDynamicSize::HT_SIZE_ABSOLUTE,{14.0,14.0}})->commence());
            m_infoWrap->addChild(m_infoLabel);
        }''')
p.write_text(s)
PY
[[ $(git -C "$work/source" diff --name-only) == src/ui/Dialog.cpp ]]
git -C "$work/source" diff --check
git -C "$work/source" diff
cmake -S "$work/source" -B "$work/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/build" --parallel 2
test -x "$work/build/hyprpolkitagent"
systemctl --user is-active hyprpolkitagent.service
echo "POLKIT_STATUS_BUILD=PASS"
echo "Candidate: $work/build/hyprpolkitagent"
