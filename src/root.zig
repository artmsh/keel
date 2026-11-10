//! keel: the wire layer barge (the server) and tender (the client) share.
//! So far the NFSv4 numbers; XDR, ONC RPC and fattr4 follow (barge
//! docs/shared-core.md).
pub const nfs4 = @import("nfs4.zig");

test {
    _ = @import("tests.zig");
}
