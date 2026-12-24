#!/bin/sh
# Not position independent on purpose: some file managers take a PIE program for a library and won't start it.
cd "$(dirname "$0")" || exit 1
exec gcc -Os -Wall -Wextra -static -nostdlib -no-pie -fno-pie -ffreestanding -fno-stack-protector \
    -fno-tree-loop-distribute-patterns -fcf-protection=none -Wl,--build-id=none -Wl,-z,noexecstack -s \
    -o "../../Install Wine for ZBrush" launcher.c
