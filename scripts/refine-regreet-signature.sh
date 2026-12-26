#!/usr/bin/env bash
set -euo pipefail
work=$(realpath "${1:?Pass existing ReGreet source directory}")
[[ "$work" == "$HOME"/.oxy7-regreet.*/ReGreet-0.5.0 ]]
cd "$work"
python3 - <<'PY'
from pathlib import Path
p=Path("src/gui/templates.rs")
q=Path("src/gui/component.rs")
s=p.read_text()
c=q.read_text()
def replace(s,a,b,n=1):
    assert s.count(a)==n, a
    return s.replace(a,b)
s=replace(s,'set_label: "Enter Manually",','set_label: "Select User",',1) if s.count('set_label: "Enter Manually",')==1 else s
assert s.count('set_label: "Enter Manually",')==2
s=s.replace('set_label: "Enter Manually",','set_label: "Select User",',1)
s=s.replace('set_label: "Enter Manually",','set_label: "Select Session",',1)
c=replace(c,'    // If the last user is known, show their login initially.', '''    // Use a reserved ID that cannot be a Unix username or desktop session name.
    widgets.ui.usernames_box.append(Some("\\0oxy7-other-user"), "Other User…");
    widgets.ui.sessions_box.append(Some("\\0oxy7-custom-session"), "Custom Session…");

    // If the last user is known, show their login initially.'''.replace('\\0','__oxy7_reserved__:'))
# Reserved IDs must not collide with real entries. Use explicit assertions before append.
c=replace(c,'    widgets.ui.usernames_box.append(Some("__oxy7_reserved__:oxy7-other-user"),', '    assert!(!model.sys_util.get_users().iter().any(|(_, id)| id == "__oxy7_reserved__:oxy7-other-user"));\n    assert!(!model.sys_util.get_sessions().contains_key("__oxy7_reserved__:oxy7-custom-session"));\n    widgets.ui.usernames_box.append(Some("__oxy7_reserved__:oxy7-other-user"),')
c=replace(c,'''                    ] => move |this| sender.input(
                        Self::Input::UserChanged(
                            UserSessInfo::extract(this, &username_entry, &sessions_box, &session_entry)
                        )
                    ),''','''                    ] => move |this| {
                        if this.active_id().as_deref() == Some("__oxy7_reserved__:oxy7-other-user") {
                            this.set_active(None);
                            sender.input(Self::Input::ToggleManualUser);
                        } else {
                            sender.input(Self::Input::UserChanged(
                                UserSessInfo::extract(this, &username_entry, &sessions_box, &session_entry)
                            ));
                        }
                    },''')
c=replace(c,'                    set_active_id: model.updates.active_session_id.as_deref(),','''                    set_active_id: model.updates.active_session_id.as_deref(),
                    connect_changed[sender] => move |this| {
                        if this.active_id().as_deref() == Some("__oxy7_reserved__:oxy7-custom-session") {
                            this.set_active(None);
                            sender.input(Self::Input::ToggleManualSess);
                        }
                    },''')
c=replace(c,'''                user_toggle {
                    #[track(model.updates.changed(Updates::input_mode()))]
                    set_sensitive: !model.updates.is_input(),''','''                user_toggle {
                    #[track(model.updates.changed(Updates::manual_user_mode()) || model.updates.changed(Updates::input_mode()))]
                    set_visible: model.updates.manual_user_mode && !model.updates.is_input(),
                    #[track(model.updates.changed(Updates::input_mode()))]
                    set_sensitive: !model.updates.is_input(),''')
c=replace(c,'''                sess_toggle {
                    #[track(model.updates.changed(Updates::input_mode()))]
                    set_visible: !model.updates.is_input(),''','''                sess_toggle {
                    #[track(model.updates.changed(Updates::manual_sess_mode()) || model.updates.changed(Updates::input_mode()))]
                    set_visible: model.updates.manual_sess_mode && !model.updates.is_input(),''')
p.with_suffix(".rs.v6").write_text(p.read_text())
q.with_suffix(".rs.v6").write_text(q.read_text())
p.write_text(s)
q.write_text(c)
PY
cargo build --frozen --release --all-features -j 2
echo REGREET_SIGNATURE_BUILD=PASS
