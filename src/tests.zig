const std = @import("std");
const nfs4 = @import("nfs4.zig");

test "the numbers barge and tender used before keel, and the three tender had named wrong" {
    try std.testing.expectEqual(10007, @backingInt(nfs4.Status.badtype));
    try std.testing.expectEqual(10008, @backingInt(nfs4.Status.delay));
    try std.testing.expectEqual(10036, @backingInt(nfs4.Status.badxdr));
    try std.testing.expectEqual(10037, @backingInt(nfs4.Status.locks_held));
    try std.testing.expectEqual(10065, @backingInt(nfs4.Status.req_too_big));
    try std.testing.expectEqual(10066, @backingInt(nfs4.Status.rep_too_big));
    try std.testing.expectEqualStrings("delay", nfs4.statusName(10008).?);
    try std.testing.expectEqualStrings("noent", nfs4.statusName(2).?);
    try std.testing.expectEqual(null, nfs4.statusName(9999));
    try std.testing.expectEqual(53, @backingInt(nfs4.Op.sequence));
    try std.testing.expectEqual(41, @backingInt(nfs4.Op.bind_conn_to_session));
    try std.testing.expectEqual(71, @backingInt(nfs4.Op.clone));
    try std.testing.expectEqual(10044, @backingInt(nfs4.Op.illegal));
    try std.testing.expectEqual(11, @backingInt(nfs4.CbOp.sequence));
    try std.testing.expectEqual(4, @backingInt(nfs4.CbOp.recall));
    try std.testing.expectEqual(1, @backingInt(nfs4.Ftype.reg));
    try std.testing.expectEqual(1, nfs4.Attr.type);
    try std.testing.expectEqual(75, nfs4.Attr.suppattr_exclcreat);
    try std.testing.expectEqual(0x2, nfs4.create_session4_flag_conn_back_chan);
    try std.testing.expectEqual(0x100, nfs4.seq4_status_restart_reclaim_needed);
    try std.testing.expectEqual(128, nfs4.nfs4_fhsize);
}

test "an operation or status a later RFC adds still decodes, as a number with no name" {
    const op: nfs4.Op = @fromBackingInt(76);
    try std.testing.expectEqual(76, @backingInt(op));
    try std.testing.expectEqual(null, std.enums.tagName(nfs4.Op, op));
}
