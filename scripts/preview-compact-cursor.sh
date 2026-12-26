#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
candidate=$(realpath "${1:?ReGreet binary required}")
[[ -x "$candidate" ]]
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export XCURSOR_PATH="$work/icons:/usr/share/icons"
export XCURSOR_THEME=OXY7-Compact XCURSOR_SIZE=24 WLR_BACKENDS=wayland
export WAYLAND_DISPLAY="$(systemctl --user show-environment | sed -n 's/^WAYLAND_DISPLAY=//p')"
[[ -n "$WAYLAND_DISPLAY" ]]
python3 - "$work/icons" <<'PY'
import pathlib, struct, sys
src = pathlib.Path('/usr/share/icons/Adwaita/cursors')
root = pathlib.Path(sys.argv[1])
dst = root / 'OXY7-Compact' / 'cursors'
dst.mkdir(parents=True)
(dst.parent / 'index.theme').write_text('[Icon Theme]\nName=OXY7-Compact\n')
image_type = 0xfffd0002
def pack(*values):
    return struct.pack('<' + 'I'*len(values), *values)
def read(data, offset, count):
    return struct.unpack_from('<'+'I'*count, data, offset)
for p in sorted(src.iterdir()):
    if not p.is_file():
        continue
    data = p.read_bytes()
    magic, header, version, count = read(data, 0, 4)
    assert magic == 0x72756358, p.name
    entries = [read(data, header+12*i, 3) for i in range(count)]
    sizes = [size for kind,size,pos in entries if kind == image_type]
    assert sizes, p.name
    chosen = min(sizes, key=lambda n: abs(n-24))
    frames = []
    for kind,size,pos in entries:
        if kind != image_type or size != chosen:
            continue
        h,t,s,v,w,ht,x,y,delay = read(data,pos,9)
        assert h >= 36 and w and ht and x < w and y < ht
        nw,nh = max(1,round(w*16/chosen)),max(1,round(ht*16/chosen))
        # Nearest-neighbor preserves premultiplied ARGB and needs no dependencies.
        pixels = b''.join(data[pos+h+4*(min(ht-1,int((yy+.5)*ht/nh))*w+min(w-1,int((xx+.5)*w/nw))):pos+h+4*(min(ht-1,int((yy+.5)*ht/nh))*w+min(w-1,int((xx+.5)*w/nw)))+4] for yy in range(nh) for xx in range(nw))
        assert len(pixels)==nw*nh*4
        frames.append(pack(36,image_type,24,v,nw,nh,min(nw-1,round(x*nw/w)),min(nh-1,round(y*nh/ht)),delay)+pixels)
    offset=16+12*len(frames)
    toc=[]
    for frame in frames:
        toc.append(pack(image_type,24,offset))
        offset+=len(frame)
    (dst/p.name).write_bytes(pack(magic,16,version,len(frames))+b''.join(toc)+b''.join(frames))
assert all((dst/n).is_file() for n in ('default','left_ptr','text','pointer'))
# Cage may explicitly request the default theme.
(root/'default').symlink_to('OXY7-Compact')
print('COMPACT_CURSOR_ASSETS=PASS',len(list(dst.iterdir())))
PY
python3 - "$repo/configs/greetd/regreet.toml" "$work/regreet.toml" <<'PY'
import pathlib,re,sys,tomllib
s=pathlib.Path(sys.argv[1]).read_text()
s,n=re.subn(r'(?m)^\s*cursor_theme_name\s*=.*$', 'cursor_theme_name = "OXY7-Compact"',s)
assert n==1, 'Expected one cursor_theme_name setting'
tomllib.loads(s)
pathlib.Path(sys.argv[2]).write_text(s)
PY
echo "Preview only; stop with Ctrl+C. Do not enter real credentials."
cage -D -- "$candidate" --demo --config "$work/regreet.toml" --style "$repo/configs/greetd/regreet.css" --logs "$work/regreet.log"
