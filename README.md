# keel

The wire layer that [barge](https://github.com/artmsh/barge) (an NFSv4.1/4.2 server) and
[tender](https://github.com/artmsh/tender) (a read-only NFSv4.1/4.2 client) share, as a Zig 0.17 module. A keel is
the part of a boat's hull every other part is built on. Each of the two programs wrote its own copy of this
layer, and the copies drifted: tender named three status codes wrong. barge's
[docs/shared-core.md](https://github.com/artmsh/barge/blob/main/docs/shared-core.md) lays out the plan. This
repository holds its first step, the protocol numbers. XDR, ONC RPC framing and the fattr4 codec come next.

## What is in it

`src/nfs4.zig` is generated from the XDR the RFCs publish: RFC 7863 (NFSv4.2, which contains NFSv4.1
whole), RFC 8276 (extended attributes) and RFC 8275 (`mode_umask`). Every enum and const of that XDR
appears with the RFC's own name in lower case, and the shared prefix comes off an enum's members, so
`NFS4ERR_DELAY` is `Status.delay`, `OP_BIND_CONN_TO_SESSION` is `Op.bind_conn_to_session` and
`FATTR4_SIZE` is `Attr.size`.

| Name | What |
|---|---|
| `Status` | `nfsstat4`, 113 values, with `statusName(u32)` for logs |
| `Op`, `CbOp` | operations (74, xattr ones included) and callback operations (14) |
| `Attr` | attribute numbers, the bits of a `bitmap4` |
| `Ftype` | `nfs_ftype4` |
| `program`, `version`, `Proc`, `cb_version`, `CbProc` | the RPC program and procedures |
| 29 other enums | `StableHow`, `Createmode`, `ChannelDirFromClient`, `OpenDelegationType`, … |
| 171 consts | flags and limits: `exchgid4_flag_use_non_pnfs`, `create_session4_flag_conn_back_chan`, `seq4_status_cb_path_down`, `access4_read`, `nfs4_fhsize`, … |

Every enum is non-exhaustive, so a number a later RFC adds still decodes as a value with no name.

```zig
const nfs4 = @import("keel").nfs4;

if (status == @backingInt(nfs4.Status.delay)) retryLater();
log("{s}", .{nfs4.statusName(status) orelse "unknown"});
```

## Using it

`build.zig.zon`, pinned by hash so a build is tied to the exact numbers it used:

```zig
.keel = .{ .url = "git+https://github.com/artmsh/keel.git#<commit>", .hash = "…" },
```

`zig fetch --save 'git+https://github.com/artmsh/keel.git#<commit>'` writes that line. Don't use the
`/archive/<commit>.tar.gz` URL. Zig 0.17.1 hashes that tarball without its `keel/` top directory, but
caches it with that directory still in place, so the next build in a project fails with "hash mismatch".
Then in `build.zig`:

```zig
const keel = b.dependency("keel", .{ .target = target, .optimize = optimize });
exe.root_module.addImport("keel", keel.module("keel"));
```

The module has no state and no I/O, so it builds for every target the two programs do: macOS, the NAS
(`arm-linux-musleabi`, `generic+v7a`) and 32-bit Tizen ARM.

## Changing it

Never edit `src/nfs4.zig`. `tools/gen.py` writes it from `tools/rfc/`, and `tools/gen.py --check` fails if
the file differs from what the RFCs give. `tools/check.py` compares the result with a source the generator
never reads: the RFCs' error tables, their "Operation N: NAME" headings and their attribute tables. It
agrees on every number. RFC 8881's attribute table spells two names in the singular (`fs_layout_type`,
`layout_type`), where its normative XDR has `FATTR4_FS_LAYOUT_TYPES` and `FATTR4_LAYOUT_TYPES`; keel uses
the XDR names.

```
python3 tools/gen.py --check
python3 tools/check.py
zig build test
```

## License

Apache-2.0, see [LICENSE](LICENSE).
