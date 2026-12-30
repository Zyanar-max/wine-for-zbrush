#!/bin/sh
# Builds maxon/files/winhttp.dll with mingw-w64 (Debian/Ubuntu: gcc-mingw-w64-x86-64).
cd "$(dirname "$0")" && x86_64-w64-mingw32-gcc -O2 -s -shared -municode -Wall -o winhttp.dll winhttp.c thunks.S winhttp.def -static-libgcc
