const std = @import("std");
const uucode = @import("uucode");

pub fn main() !void {
    const stdout = std.fs.File.stdout();
    var buffer: [4096]u8 = undefined;
    var codepoint: usize = 0;
    while (codepoint < 0x110000) {
        const count = @min(buffer.len, 0x110000 - codepoint);
        for (buffer[0..count], codepoint..) |*slot, scalar| {
            slot.* = if (scalar >= 0xD800 and scalar <= 0xDFFF)
                0
            else
                @intCast(uucode.get(.width, @intCast(scalar)));
        }
        try stdout.writeAll(buffer[0..count]);
        codepoint += count;
    }
}
