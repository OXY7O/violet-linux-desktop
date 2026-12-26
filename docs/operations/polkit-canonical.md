# Canonical Polkit candidate

V1 compiled but is rejected for design compliance. V2 introduces a left-aligned header, subtitle, divider, wider command and native prompt, and right-aligned actions. Identity and dynamic PAM controls remain intact. Native eye glyph, internal input padding and separate details row are still limitations; this is not final visual acceptance. Run `bash scripts/build-polkit-canonical.sh` unprivileged. No installation or service change. Review downstream Arch patches before runtime deployment.
