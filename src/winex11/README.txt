Small additions to Wine's winex11.so (runner soda-11.0-10). The program never ships winex11.so: it copies the runner
from your computer and writes the bytes listed in maxon/files/patches.json, after checking the original bytes and the
checksums. The code between the original functions was assembled from these files:
  offset.S  a window drawn by another process (WebView2) is put at the right place
  expose.S  when something covered the window, those child windows are told to draw again (no white window)
  class.S   every program gets its own window class, so it can have its own icon in the dock
Build: as --64 -o x.o x.S; ld -Ttext=<address> --defsym <function>=<address> ... ; objcopy -O binary -j .text
