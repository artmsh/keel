#!/usr/bin/env python3
"""Check src/nfs4.zig against the RFCs' prose, a source the generator never reads.

gen.py reads the XDR. This reads the error tables, the "Operation N: NAME"
section headings and the attribute tables of RFC 8881, RFC 7862, RFC 8276
and RFC 8275, and fails on any number that differs from src/nfs4.zig or
any name the prose has and the file lacks.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RFC = ROOT / 'tools' / 'rfc'
zig = (ROOT / 'src' / 'nfs4.zig').read_text()


def zig_enum(name):
    body = re.search(r'pub const %s = enum\(u32\) \{(.*?)\n\};' % name, zig, re.S).group(1)
    return {a.strip('@"'): int(b, 0) for a, b in re.findall(r'^\s+(@?"?\w+"?) = (\w+),', body, re.M)}


def zig_attrs():
    body = re.search(r'pub const Attr = struct \{(.*?)\n\};', zig, re.S).group(1)
    return {a.strip('@"'): int(b) for a, b in re.findall(r'pub const (\S+) = (\d+);', body)}


status, ops, cbops, attrs = zig_enum('Status'), zig_enum('Op'), zig_enum('CbOp'), zig_attrs()
prose_err, prose_op, prose_cb, prose_attr = {}, {}, {}, {}
for rfc in ('rfc8881.txt', 'rfc7862.txt', 'rfc8276.txt', 'rfc8275.txt'):
    text = (RFC / rfc).read_text()
    for n, v in re.findall(r'\|\s*NFS4ERR_([A-Z0-9_]+)\s*\|\s*(\d+)\s*\|', text):
        prose_err[n.lower()] = int(v)
    for v, n in re.findall(r'^\d+\.\d+\.\s+Operation (\d+): ([A-Z_]+)', text, re.M):
        (prose_cb if n.startswith('CB_') else prose_op)[n.lower().removeprefix('cb_')] = int(v)
    for n, v in re.findall(r'^\s*\|\s*([a-z][a-z0-9_]+)\s*\|\s*(\d+)\s*\|\s*[a-z_0-9<>]+\s*\|\s*(?:R|W|R W)\s*\|', text, re.M):
        prose_attr[n] = int(v)

# RFC 8881's attribute table says fs_layout_type (62) and layout_type (64);
# its XDR, which is normative, says FATTR4_FS_LAYOUT_TYPES and FATTR4_LAYOUT_TYPES.
ALIASES = {'fs_layout_type': 'fs_layout_types', 'layout_type': 'layout_types'}
prose_attr = {ALIASES.get(n, n): v for n, v in prose_attr.items()}

bad = 0
for label, prose, mine in (('status', prose_err, status), ('op', prose_op, ops), ('cb op', prose_cb, cbops), ('attribute', prose_attr, attrs)):
    for n, v in sorted(prose.items(), key=lambda kv: kv[1]):
        if n not in mine:
            print(f'{label} {n} = {v}: in the RFC prose, not in src/nfs4.zig'); bad += 1
        elif mine[n] != v:
            print(f'{label} {n}: prose {v}, src/nfs4.zig {mine[n]}'); bad += 1
    print(f'{label}: {len(prose)} in the prose, {len(mine)} in src/nfs4.zig')
sys.exit(1 if bad else 0)
