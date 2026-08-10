const config = @import("config.zig");
const config_x = @import("config.x.zig");
const wcwidth = config_x.wcwidth;
const grapheme_break_no_control = config_x.grapheme_break_no_control;

fn computeWidth(
    alloc: @import("std").mem.Allocator,
    cp: u21,
    data: anytype,
    backing: anytype,
    tracking: anytype,
) @import("std").mem.Allocator.Error!void {
    _ = alloc;
    _ = cp;
    _ = backing;
    _ = tracking;
    if (data.wcwidth_zero_in_grapheme and
        !data.is_emoji_modifier and
        data.grapheme_break_no_control != .prepend)
    {
        data.width = 0;
    } else {
        data.width = @min(2, data.wcwidth_standalone);
    }
}

const width = config.Extension{
    .inputs = &.{
        "wcwidth_standalone",
        "wcwidth_zero_in_grapheme",
        "is_emoji_modifier",
        "grapheme_break_no_control",
    },
    .compute = &computeWidth,
    .fields = &.{.{ .name = "width", .type = u2 }},
};

pub const tables = [_]config.Table{.{
    .name = "buildtime",
    .extensions = &.{ wcwidth, grapheme_break_no_control, width },
    .fields = &.{width.field("width")},
}};
