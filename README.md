# Wine for ZBrush with Maxon App

**English** | [Magyar](README_HU.md) | [Polski](README_PL.md)

Run **ZBrush** on RHEL 9 and compatible Linux systems (Rocky Linux, AlmaLinux), on X11, set up with a few clicks. A setup window installs everything ZBrush needs (**Bottles**, the right Wine version, Visual C++), runs ZBrush's own installer and fixes the things that don't work in Wine by themselves: pen pressure, canvas tearing, file dialogs, icons and more. No terminal needed.

![ZBrush 2026.2.1 and the Maxon App on a Rocky Linux 9.9 desktop, with a sculpt of 101 million points](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026-desktop.jpg)

> [!IMPORTANT]
> **You need your own valid ZBrush license from Maxon.** Anyone can get one at [maxon.net](https://www.maxon.net/en/zbrush).
>
> - **This project only fixes the Wine side.** It patches a separate copy of Wine and adds a few helper files and settings, so that ZBrush and the Maxon App run on Linux.
> - **It doesn't change any of Maxon's files.** What it does change is listed under [What it changes](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#what-it-changes), and the source is in `src`.
> - **It contains no Maxon software:** no ZBrush, no Maxon App, no license and no serial number. You download Maxon's own installer yourself.
> - **It doesn't bypass or replace licensing.** You sign in and activate in Maxon's own windows, as on Windows. Cracked copies are not supported.
>
> This is an unofficial project, not affiliated with or endorsed by Maxon. ZBrush and Maxon are trademarks of their owner. This project was made for personal use.

![The Maxon App and ZBrush 2026.2.1 side by side on Linux](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026-maxon-app.png)

![ZBrush 2026.2.1 on Linux](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026.png)

## Install

1. **[Download the latest release](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)** and unpack it.
2. Double-click **Install Wine for ZBrush**.
3. Follow the window. **[Step-by-step guide with pictures](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/SETUP.md)**

> **Supported systems: X11 only, RHEL 9 family only.** This package is made for Red Hat Enterprise Linux 9 and its compatible rebuilds, with a GNOME on **X11** session (at login, click the gear and choose the X11 / Xorg session). It was tested on Rocky Linux 9. **Wayland isn't supported**, not even through XWayland, and other distros aren't targeted. In a Wayland session the setup window only warns you; you can still install, at your own risk.

## Maxon App problems and their fixes

| # | Problem in the Maxon App under Wine | Fix |
|---|---------|-----|
| 1 | Sign-in fails: Maxon's server answers *400 Bad Request*, because Wine sends the request type in lowercase | `winhttp.dll` sends it in uppercase, as Windows does ([Wine bug 61095](https://bugs.winehq.org/show_bug.cgi?id=61095)) |
| 2 | Sign-in doesn't finish, because Wine refuses requests that contain an empty header line and never sends them | `winhttp.dll` takes the empty lines out ([Wine bug 61096](https://bugs.winehq.org/show_bug.cgi?id=61096)) |
| 3 | After signing in, the page stays on *"Waiting for Maxon App"*: Wine ignores the app's own `mxapp://` links | The links are registered where Wine finds them |
| 4 | Maxon's installer stops halfway, and the Maxon App then only shows a spinner, because Microsoft WebView2 is missing | WebView2 is installed first |
| 5 | The window stays empty: the part of WebView2 that draws crashes | WebView2 draws with Vulkan (a setting for WebView2 only) |
| 6 | The page is drawn in the wrong place, over the title bar | Wine patch (winex11) |
| 7 | The window turns white after another window covered it, or stays black after the start | Wine patch (winex11), and `winhttp.dll` asks the page to draw itself again |
| 8 | On GNOME, the window has a Windows-style title bar | Wine patch (winex11): your desktop draws the frame |
| 9 | The Maxon App and ZBrush share one icon in the dock | Wine patch (winex11): each has its own |
| 10 | A ZBrush installed or updated by the Maxon App has none of the fixes | They are put on by themselves after every installation, and a window shows each one |
| 11 | The Maxon App keeps drawing in the background while you sculpt | It's minimised after 8 seconds without use while ZBrush runs; click it and it's back |

None of Maxon's own files is changed. Not fixed: see [Known limitations](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#known-limitations).

## ZBrush problems and their fixes

| # | Problem | Fix |
|---|---------|-----|
| 1 | Pen pressure stops working after you touch the mouse | Wine patch (winex11) |
| 2 | Pen pressure stops working after a dialog (e.g. Import) | Wine patch (wintab32) |
| 3 | Tearing near the top of the canvas while rotating | Wine patch (winex11) |
| 4 | Ugly Windows-style Open/Import/Save/Export windows | Uses your desktop's own file chooser (GNOME/KDE) |
| 5 | Decimation Master hangs at ~90% or crashes, or big models rotate slowly because ZBrush uses only **one** processor core | Checks for Microsoft `vcomp140` and the DLL override. If its version uses only one core under Wine, ZBrush gets the good copy it brings along itself |
| 6 | *"ZBrush is not responding"* after 5 s while loading | GNOME waits 20 s instead, for all programs (on by default in the setup window, can be switched off) |
| 7 | ZBrush files (.ztl, .zpr, .zbp, .zmt, .zsc…) show a blank page and don't open | ZBrush's own file icons, and double-click opens them in ZBrush. If an open folder still shows blank pages, refresh the file manager (F5) |
| 8 | Message boxes (*"Save changes before closing?"*) look like Windows 95 | GNOME message boxes, centered on ZBrush |
| 9 | No menu entry, and a running ZBrush shows the Bottles icon in the dock | Menu entry with ZBrush's icon (if you already have one, it's kept and only routed through the launcher), only one ZBrush at a time, and ZBrush's own icon in the dock |
| 10 | ZBrush's files (ZBrushes, ZProjects, ZStartup…) are buried deep in a hidden folder | A **ZBrush** link in `~/Applications` that opens ZBrush's program folder |
| 11 | *"failed to set protection"* when a program starts (SELinux, on by default on RHEL and Rocky) | Checks the SELinux setting; the setup window can fix it with a button, `install.sh` tells you the command |
| 12 | New bottles use Wine's slower default synchronization | Turns on **fsync** if the kernel supports it (Linux 5.16+, Rocky/RHEL 9). Only the default is changed, your own choice is kept |

## Tested on

| | Workstation | Lenovo T495 |
|---|---|---|
| CPU | AMD Ryzen 9 5900X | AMD Ryzen 5 PRO 3500U |
| GPU | NVIDIA GeForce RTX 3090 | AMD Radeon Vega 8 (integrated) |
| System | Rocky Linux 9, GNOME on X11 | Rocky Linux 9, GNOME on X11 |
| ZBrush | 2023.2, and 2026.2.1 from the Maxon App | 2023.2, and 2027.1.1 from the Maxon App |

More about the tests: [Tested on](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#tested-on).

## Read more

- **[Setup guide with pictures](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/SETUP.md)**, also pen pressure, UI size and a sharp canvas
- [Known limitations](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#known-limitations)
- [Uninstall](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#uninstall)
- [What it changes on your computer](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#what-it-changes)
- [What it doesn't protect you from](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#what-this-package-doesnt-protect-you-from)
- [By hand, in a terminal](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#by-hand-installsh)
- [The Wine bugs, technically](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#the-wine-bugs)

> **I made this for my own setup and I'm sharing it as is. There's no support, so please don't contact me about it.** If it doesn't work on your system, the trash button in the setup window (or `sh install.sh --uninstall`) removes the fixes again. Use it at your own risk.
>
> Vibe-coded with [Claude](https://claude.com/claude-code) (Claude Code): the Wine bugs were tracked down and patched, and the file dialog, the installer and the setup window were written in conversation with Claude.

## Credits

The penguin in the setup window is Tux, by Larry Ewing (lewing@isc.tamu.edu) and The GIMP. ZBrush's icon isn't in this package; the window takes it from your installed ZBrush. ZBrush is a trademark of Maxon, and this project has nothing to do with Maxon.
