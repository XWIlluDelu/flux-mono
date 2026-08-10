const std = @import("std");

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{});
    const uucode = b.dependency("uucode", .{
        .target = target,
        .optimize = optimize,
        .build_config_path = b.path("uucode_config.zig"),
    });
    const exe = b.addExecutable(.{
        .name = "flux-width-oracle",
        .root_module = b.createModule(.{
            .root_source_file = b.path("oracle.zig"),
            .target = target,
            .optimize = optimize,
        }),
    });
    exe.root_module.addImport("uucode", uucode.module("uucode"));
    b.installArtifact(exe);
}
