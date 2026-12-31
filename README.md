# Wine for ZBrush with Maxon App

**English** | [Magyar](README_HU.md) | [Polski](README_PL.md)

Run **ZBrush** on RHEL 9 and compatible Linux systems (Rocky Linux, AlmaLinux), on X11, set up with a few clicks. A setup window installs everything ZBrush needs (**Bottles**, the right Wine version, Visual C++), runs ZBrush's own installer and fixes the things that don't work in Wine by themselves: pen pressure, canvas tearing, file dialogs, icons and more. No terminal needed.

> [!IMPORTANT]
> **You need your own valid ZBrush license from Maxon.** Anyone can get one at [maxon.net](https://www.maxon.net/en/zbrush).
>
> - **This project only fixes the Wine side.** It patches a separate copy of Wine and adds a few helper files and settings, so that ZBrush and the Maxon App run on Linux.
> - **It doesn't change any of Maxon's files.** What it does change is listed under [What it changes](#what-it-changes), and the source is in `src`.
> - **It contains no Maxon software:** no ZBrush, no Maxon App, no license and no serial number. You download Maxon's own installer yourself.
> - **It doesn't bypass or replace licensing.** You sign in and activate in Maxon's own windows, as on Windows. Cracked copies are not supported.
>
> This is an unofficial project, not affiliated with or endorsed by Maxon. ZBrush and Maxon are trademarks of their owner. This project was made for personal use.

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

None of Maxon's own files is changed. Not fixed: see [Known limitations](#known-limitations).

## ZBrush from the Maxon App

*New in 2.1: tested on both computers [below](#tested-on).*

![The setup window installs the Maxon App](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/maxon-app-setup.png)

![The Maxon App installs ZBrush, and the window shows it](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-from-maxon-app.png)

![ZBrush 2026.2.1 on Linux](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026.png)

1. Open the setup window ([how](#install-the-setup-window)) and click *Continue…* next to **With the Maxon App**. A second window opens. It lists everything it is going to do, and nothing starts until you click *Install*.
2. Download the **Windows** version of the Maxon App from [Maxon's page](https://www.maxon.net/en/downloads) (there is a button for it) and choose the downloaded file, wherever you saved it. The setup never downloads the Maxon App for you.
3. Click *Install*. It makes a separate bottle called `Maxon` with its own copy of Wine, downloads **Microsoft WebView2** from microsoft.com (about 300 MB; the Maxon App's window is drawn with it), and opens Maxon's own installer for you to click through.
4. Start the Maxon App, sign in, and install ZBrush in it as on Windows. A window opens by itself: it shows the download and the installation, then puts the fixes on ZBrush one by one and says what each of them did. This window only shows what happens; you control the installation in the Maxon App. Updates work the same way.
5. Start ZBrush from the app menu, the dock or the Maxon App.

A ZBrush you already have in another bottle is not touched, and it keeps the double-click on ZBrush files. If you have none, the ZBrush from the Maxon App gets it.

**Repair or remove:** *Maxon App: repair or remove* in the app menu. *Repair* works in the same bottle, so your license stays. *Remove* takes away the menu entries, the icons and this program; the bottle with the Maxon App and ZBrush stays until you delete it in Bottles.

**[Download the latest release](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)**, unpack it, and double-click **Install Wine for ZBrush**.

> **Supported systems: X11 only, RHEL 9 family only.** This package is made for Red Hat Enterprise Linux 9 and its compatible rebuilds, with a GNOME on **X11** session (at login, click the gear and choose the X11 / Xorg session). It was tested on Rocky Linux 9. **Wayland isn't supported**, not even through XWayland, and other distros aren't targeted. In a Wayland session the setup window only warns you; you can still install, at your own risk.

> **I made this for my own setup and I'm sharing it as is. There's no support, so please don't contact me about it.** If it doesn't work on your system, the trash button in the setup window (or `sh install.sh --uninstall`) removes the fixes again. Use it at your own risk.
>
> Vibe-coded with [Claude](https://claude.com/claude-code) (Claude Code): the Wine bugs were tracked down and patched, and the file dialog, the installer and the setup window were written in conversation with Claude.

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

## Install: the setup window

1. Download the release zip only from this GitHub page (to check it, see [Is the zip the original one?](#is-the-zip-the-original-one)), unpack it, and double-click **Install Wine for ZBrush** (the blue icon). It is a tiny program that only starts `setup.py`; its source is in `src/launcher`. In a terminal: `sh setup.sh`.
2. Whatever is missing gets installed: Flatpak (asks for your password) and [Bottles](https://usebottles.com) from Flathub (a big download). For Bottles you choose *Only me* (no password) or *Everyone* on this computer. What you already have is skipped.
3. Under *New ZBrush* choose one of the two ways:
   - **With the Maxon App** (newer ZBrush versions come only from there): see [above](#zbrush-from-the-maxon-app).
   - **With ZBrush's own installer** (`.exe`), if you have one. The window downloads the right Wine version, creates a bottle, installs Visual C++, opens ZBrush's own installer for you to click through, and applies all the fixes above. A list shows how each fix went, and it stays on the last page.
4. Start ZBrush from the app menu, and turn on **Preferences → Tablet → Use Tablet** (see [below](#set-these-in-zbrush-yourself-after-installing)).

The first page also checks your computer. If SELinux would block Wine, *Allow…* fixes it; if the memory limit is low, *Set…* raises it. Both ask for your password.

**Folders ZBrush can use:** *Choose…* on the first page (or the button on the last page) opens a list. Switch Desktop, Documents, Downloads and Pictures on or off, or add your own folder, then click *Save*. At first nothing is added. What is on can be read, changed and deleted by every program in Bottles, not only by ZBrush. Network drives (NAS), your whole home folder, hidden folders and system folders can't be added. You can come back and change it any time.

The setup can't check whether the installer you choose is genuine; only the tested version of the Maxon App is recognised by its checksum. Use only what you downloaded from maxon.net yourself.

The window is in English or Hungarian; you can switch at the top left.

It also finds a ZBrush you already have in Bottles, and can **repair** it (e.g. after a Bottles update) or **remove** the fixes.

**The Maxon App, ZBrush and its license are not included.** You need Maxon's own installer and your own valid license. You sign in and activate the license yourself, in Maxon's own windows; you type your password into Maxon's own page, and this package doesn't handle it or touch the license.

**What passes through this package when you sign in (only if you install with the Maxon App):** the Maxon App, its background service and ZBrush send their web requests through the package's small `winhttp.dll`, because it repairs two things in them that Wine gets wrong. These requests include your sign-in token (not your password). The DLL doesn't store, log or send it anywhere else, and it doesn't change the encryption (HTTPS) or its checks. The source is in `src/winhttp`. The Maxon App keeps you signed in with data in the bottle; Wine protects such data less than Windows does, so don't run programs you don't trust in Bottles.

If something goes wrong, the log is `~/.cache/wine-for-zbrush-setup.log`.

### Is the zip the original one?

The release page shows the zip's SHA-256 checksum, and the `.sha256` file next to the zip contains it too. If you want to check your download, open a terminal in the folder with both files and run `sha256sum -c wine-for-zbrush-2.1.3.zip.sha256`. It must say `OK`. This is optional.

### What this package doesn't protect you from

The Bottles Flatpak keeps Windows programs away from most of your files, but it isn't complete protection. Worth knowing:

- **Nothing scans your downloads.** Linux has no built-in counterpart of Windows Defender or SmartScreen. ZBrush plugins are programs: get them only from sources you trust. A brush, an alpha or a picture is never an `.exe`, `.scr`, `.bat`, `.lnk` or `.msi`.
- **Internet:** ZBrush, its plugins and every other program in Bottles can go online. A normal firewall setup only filters connections coming in, not these.
- **The folders you allow:** a harmful program in Bottles could read, change, delete or send the files in them. Don't keep invoices, IDs or passwords there, and have a backup Bottles can't reach.
- **X11:** a running program can see the keyboard, the clipboard and the screen, also of your other programs.
- **SELinux:** if you clicked *Allow…*, one rule (`selinuxuser_execmod`) is looser for all programs you start, not only for Wine. SELinux itself stays on. Undo: `sudo setsebool -P selinuxuser_execmod 0`, but then Wine may not start.
- **WebView2 (only with the Maxon App):** it's downloaded from microsoft.com over HTTPS. It's always the newest version, so the setup can't compare it with a checksum known in advance.
- **The checksum above** shows that the download is intact. It can't help if somebody takes over the GitHub page and replaces both files.

## By hand: `install.sh`

If you already have ZBrush in Bottles, or prefer a terminal, `install.sh` applies the same fixes. It doesn't install Bottles or ZBrush, and it doesn't change SELinux, the memory limit or Bottles' folder permissions.

### Requirements

- [Bottles](https://usebottles.com) (Flatpak or native)
- Runner **soda-11.0-10** installed in Bottles (*Preferences → Runners*)
- ZBrush installed in a bottle (tested: ZBrush 2023.2)
- RHEL 9 or a compatible system (Rocky Linux, AlmaLinux) with an **X11** session. Wayland / XWayland isn't supported. Tested on Rocky Linux 9.8 and 9.9 with GNOME on X11.
- **SELinux (on by default on RHEL and Rocky):** if Wine doesn't start, or you get *"failed to set protection"*, run this once in a terminal, before installing ZBrush: `sudo setsebool -P selinuxuser_execmod 1`. It lets your programs modify their own loaded code, which Wine needs; SELinux stays on. Undo: the same with `0`.

### Run it

1. Close ZBrush and Bottles.
2. Run:
   ```sh
   sh install.sh
   ```
   The script finds the bottle that has `ZBrush.exe` in it. If you have more than one, use `sh install.sh --bottle NAME`.
3. Start ZBrush from the menu or the dock.

## Afterwards

**Don't change the bottle's runner in Bottles.** If you do, fixes 1–3 are lost.

**After a Bottles update**, Bottles sometimes resets the bottle, and the old Wine file dialog comes back.

In both cases click **Repair** in the setup window, or run `sh install.sh --bottle NAME --yes` again. You can do it as many times as you like.

### Start ZBrush only once

If you start a second ZBrush while one is already running, Bottles freezes. Bottles (Flatpak) runs every launch in its own sandbox, and the two break each other. The handler prevents this: `~/.local/bin/wine-for-zbrush-open` with no file starts ZBrush, but if ZBrush is already running, or still starting, you only get a notification.

The installer routes your ZBrush menu entries (`.desktop` files in `~/.local/share/applications` that start ZBrush from this bottle) through it, or creates a "ZBrush" menu entry if you have none. So starting ZBrush from the app menu or the dock is protected.

Before it starts the program, the launcher also closes a dead Bottles sandbox of the same bottle, if one was left behind: Wine's services (services.exe, winedevice.exe, ...) still running without a wineserver. Otherwise the next start can hang without a window. It never closes a sandbox that still has a wineserver, a program or the Bottles window in it.

Starting ZBrush with the ▶ button in the Bottles window isn't protected.

The handler's notifications are urgent, so GNOME shows them on top of a fullscreen ZBrush too. They close by themselves after 4 seconds.

## Set these in ZBrush yourself (after installing)

The setup doesn't change these, because they're ZBrush settings and everyone wants them a bit different.

### Pen pressure: Use Tablet must be ON

**Preferences → Tablet → Use Tablet** must be turned on. On Windows, some tablet drivers (e.g. Xencelabs) need it turned off, so if you bring your ZBrush config over from Windows, it may come in switched off. Then the pen draws like a mouse, with no pressure, even though Wine is passing the pressure through.

### UI size (HiDPI / 4K)

Use ZBrush's own setting. **Don't use Wine's DPI / scaling** (`LogPixels` or Bottles' DPI option): it causes heavy display glitches in ZBrush.

1. **Preferences → Interface → UI → Button Size**: raise it. On a 4K screen, 70–75 is about 150%.
2. Save it with **Ctrl+Shift+I** (Store UI) and restart ZBrush.

### Sharp canvas

By default the document can be smaller than the canvas area. ZBrush then stretches it, so the model looks blurry, and it gets cut off at the edges while you rotate.

1. **Document → turn Pro off.** If it's on, ZBrush keeps the old aspect ratio when you resize.
2. Set **Width / Height** to the size of your canvas area (e.g. 3240 × 1880 on 4K), then **Resize**. If the canvas is cleared, drag your model out again and press **T**.
3. Press **0** (Actual size) so it's shown 1:1.
4. **Document → Save As Startup Doc**, so it starts like this next time.

A larger document means more pixels to redraw, so rotation gets a bit slower. If it's too slow, choose a smaller size.

## Uninstall

Click the trash button next to ZBrush in the setup window, or run:

```sh
sh install.sh --uninstall
```

This restores the old runner, the original `wintab32.dll`, Wine's file dialogs, Wine's message boxes and your menu entries, and removes the `~/Applications/ZBrush` link (only the link, not ZBrush's files). Synchronization goes back to what it was. ZBrush, Bottles and your files stay. The DLL overrides, the GNOME timeout, the SELinux setting, the memory limit and Bottles' folder permissions are left as they are.

## What it changes

- Creates the runner **soda-11.0-10-zbrush**. It's a copy of soda-11.0-10 made with hard links, so it takes no extra space, with 3 small binary patches. The original runner is not touched. Before patching, the script checks the SHA-256 of the original files and the exact bytes at each patch location; if anything differs, it changes nothing.
- Points the bottle to that runner (`bottle.yml`; a backup is saved as `bottle.yml.bak-wine-for-zbrush`).
- Copies the patched `wintab32.dll` into the bottle's `system32` (the original is kept as `wintab32.dll.orig`).
- Installs `zbfiledlg.dll` and `zbfiledlg.py` into `system32` and registers them for the Windows *FileOpenDialog / FileSaveDialog* (`system.reg`; a backup is saved as `system.reg.bak-wine-for-zbrush`).
- Sets `vcomp140`/`vcomp120`/`vcomp110`/`vcomp100` to `native,builtin` in `user.reg`.
- Checks the version of `vcomp140.dll`: measured under Wine, 14.13 uses all processor cores, 14.40 and 14.51 only one. If it is newer than 14.13, the 14.13 from ZBrush's own PolyGroupIt plugin is copied next to `ZBrush.exe`. Uninstalling removes it again. No Microsoft file is in this package.
- Puts `comdlg32.dll` and `tbmsgbox.py` next to `ZBrush.exe`, sets `comdlg32` to `native,builtin` for ZBrush.exe only (`AppDefaults\ZBrush.exe\DllOverrides` in `user.reg`; a backup is saved as `user.reg.bak-wine-for-zbrush`) and takes `comdlg32` off the `KnownDLLs` list in `system.reg` (otherwise Wine always loads its own).
- File types `application/x-zbrush-tool` (.ztl), `application/x-zbrush-project` (.zpr) and `application/x-zbrush-file` (.zbp, .zmt, .zsc and the other ZBrush types, the same ones ZBrush registers on Windows), with icons taken from ZBrush's own `ZData/*_extension_icons.ico` (in `~/.local/share/icons/hicolor`, plus your icon theme if it lives in `~/.local/share/icons`, e.g. Papirus). Also a hidden "ZBrush" handler (`wine-for-zbrush-open.desktop` + `~/.local/bin/wine-for-zbrush-open`) that opens double-clicked files in the bottle. If ZBrush is already running, the file is loaded into it, like on Windows. Bottles (Flatpak) runs every launch in its own sandbox with its own wineserver, so a second ZBrush can't see the first one, and the two break each other. The handler therefore starts the second ZBrush inside the running one's sandbox (`flatpak enter`); it hands the file over and exits. Files must be in a folder the bottle can see. If a file isn't, you get a notification (*"ZBrush can't see this file"*) instead of ZBrush's *"Unable to open"*. To give Bottles access to a folder, use Flatseal or e.g. `flatpak override --user --filesystem=xdg-desktop com.usebottles.bottles` (your Desktop folder only).
- Menu entries that start ZBrush from this bottle get `Exec=` pointing to `~/.local/bin/wine-for-zbrush-open` (a backup is saved next to them as `*.bak-wine-for-zbrush`), so a second ZBrush can't be started by accident. If there's none: a "ZBrush" menu entry (`wine-for-zbrush.desktop`).
- Own icon in the dock: GNOME shows a window from the Bottles Flatpak with a menu entry's icon only if the entry's file name starts with `com.usebottles.bottles.`; otherwise you see the Bottles icon. So the menu entries get that prefix (`com.usebottles.bottles.<old name>.desktop`; a pinned dock icon stays pinned, and the uninstall gives the old names back) and a `StartupWMClass=` line with the window's class. Proton-based runners like soda give every window the same class, `steam_proton`, so the bottle gets the environment variable `SteamAppId=zbrush` (in `bottle.yml`) and ZBrush's windows become `steam_app_zbrush`.
- If ZBrush isn't saved in the bottle's program list (`bottle.yml`), adds it with Bottles' own `bottles-cli add`. Bottles may show ZBrush without having saved it. The entry stays after an uninstall.
- Creates the link `~/Applications/ZBrush` to ZBrush's program folder. If something else with that name is already there, it's left alone.
- Turns on fsync in the bottle (`sync:` in `bottle.yml`), only if it was on Wine's default and the kernel supports it.
- About 6 seconds after installing the icons, sets the permissions of your ZBrush files in Home, Desktop, Documents, Downloads and Pictures (not in subfolders) to what they already are. That makes an open file manager window show the new icons. Contents and dates don't change.
- SELinux: `install.sh` only checks it. The setup window can turn on `selinuxuser_execmod` for you, but only if you click *Allow* and enter your password.
- Memory limit: some systems (e.g. Rocky 9) allow a program only 65530 memory areas, and ZBrush can crash with big models. In the setup window you can choose `vm.max_map_count` (*Default* 65530, *Medium*, *High*, *Highest*); it's changed only if you click *Set* and enter your password. It is not an amount of RAM, so *High* is fine on small computers too. To undo it, choose *Default*; that also deletes `/etc/sysctl.d/90-wine-for-zbrush.conf`. How much RAM ZBrush itself uses is set in ZBrush: *Preferences → Mem*. `install.sh` doesn't touch it.

The Maxon App way changes only its own things:

- The bottle **Maxon** and the runner **soda-11.0-10-maxon** (hard links again, no extra space). It has the 3 patches above and 7 more places in `winex11.so`, listed with their checksums in `maxon/files/patches.json`; the source of the added code is in `src/winex11`. DXVK 3.1.1 is downloaded by Bottles if it's missing.
- `winhttp.dll` (source: `src/winhttp`) next to `Maxon.exe`, Maxon's service and `ZBrush.exe`. It repairs two kinds of web requests that Wine sends differently than Windows ([Wine bug 61095](https://bugs.winehq.org/show_bug.cgi?id=61095), [61096](https://bugs.winehq.org/show_bug.cgi?id=61096)), and redraws the Maxon App's page. It saves nothing and sends nothing anywhere else.
- Registry settings of that bottle (backups: `system.reg.bak-maxon`, `user.reg.bak-maxon`), and next to each `ZBrush.exe` the same files as above. No file of Maxon is changed.
- A copy of this package in `~/.local/share/wine-for-zbrush/app`: the menu entries start that, so you can delete the downloaded folder.
- Menu entries, icons, file types (only if no other ZBrush has them) and a link in `~/Applications` to each ZBrush version.

### The Wine bugs

1. **winex11 `update_device_mapping`** (staging/Proton patch) runs every time X switches between mouse and pen. It calls `XOpenDevice` → `XGetDeviceButtonMapping` → `XCloseDevice`, and `XCloseDevice` removes the client's XInput1 event selections for the pen. After that, no more pressure events arrive. Patch: skip the `XCloseDevice` call.
2. **wintab32 `WTPacket`**: the packet queue only holds 10 packets. If the app doesn't read it, for example while a modal dialog is open, Wine drops packets but keeps posting `WT_PACKET` messages. The app then asks for serial numbers that no longer exist and never gets pressure again. Patch: when a serial number isn't found, flush the queue.
3. **winex11 `x11drv_surface_flush`** calls `XShmPutImage` and then only `XFlush`. The app keeps drawing into the same shared memory before the X server has copied it, so the X server sometimes shows half of the new frame. Patch: use `XSync` instead of `XFlush`.

### File dialog

`zbfiledlg.dll` is a small COM wrapper around Wine's own dialog object. Every call is passed on to Wine, except `Show()`, which opens the desktop's file chooser through **xdg-desktop-portal** (the same one Flatpak apps use). The selected file is then handed back to ZBrush. If the portal can't be reached, the old Wine dialog appears. For a debug log, start ZBrush with `ZBFILEDLG_DEBUG=1`; the log is written to `system32\zbfiledlg.log`.

Files in your home folder work too, even if the bottle has no access to your home folder: the portal grants access to that one file only.

Source: `src/`. To build: `x86_64-w64-mingw32-gcc -O2 -s -shared -municode -o zbfiledlg.dll zbfiledlg.c zbfiledlg.def -lole32 -lshell32 -luuid -luser32 -static-libgcc`

### Message boxes

ZBrush asks its questions (*"Save changes before closing?"* ...) with the Windows message box, which Wine draws itself. A small `comdlg32.dll` next to `ZBrush.exe` is loaded with ZBrush (every other comdlg32 function goes on to Wine's own). It makes Wine's `MessageBoxA/W` show a GNOME (libadwaita) dialog with the same buttons instead (`tbmsgbox.py`), attached to and centered on ZBrush. Enter is the default button, Esc is Cancel, like on Windows. If the GNOME dialog can't be shown, you get Wine's message box as before. To turn it off, add `TBMSGBOX_DISABLE=1` to the bottle's environment variables in Bottles.

ZBrush is packed and looks its Windows functions up at run time, so the DLL makes the start of Wine's `MessageBoxA/W/ExA/ExW` jump to its own function, only inside ZBrush. Source: `src/msgbox` (the same DLL as in [wine-for-marmoset-toolbag](https://github.com/Zyanar-max/wine-for-marmoset-toolbag)). To build: `x86_64-w64-mingw32-gcc -O2 -s -shared -municode -o comdlg32.dll comdlg32.c msgbox.c wmfix.c thunks.S comdlg32.def -lole32 -lshell32 -luuid -luser32 -static-libgcc`

## Tested on

| | Workstation | Lenovo T495 |
|---|---|---|
| CPU | AMD Ryzen 9 5900X (12 cores / 24 threads) | AMD Ryzen 5 PRO 3500U (4 cores / 8 threads) |
| RAM | 128 GB | 16 GB |
| GPU | NVIDIA GeForce RTX 3090 | AMD Radeon Vega 8 (integrated) |
| GPU driver | NVIDIA 580.178.04 (open kernel module) | Mesa 26.2.8 (Flatpak) |
| Display | 2 × 4K (3840 × 2160) 60 Hz | 1920 × 1080 |
| Tablet | Xencelabs Pen Tablet Medium + Quick Keys (wireless dongle) | Xencelabs Pen Tablet Medium + Quick Keys (wireless dongle), the same one |
| OS | Rocky Linux 9.8 and 9.9 | Rocky Linux 9.9 |
| Tested kernels | 5.14.0-687.59.1, 687.61.1, 741.28.1, 741.32.1, 741.35.1, 741.37.1, 741.38.1 | 5.14.0-741.38.1 |
| Desktop | GNOME 40.10 on **X11** | GNOME 40.10 on **X11** |
| ZBrush | 2023.2 (perpetual), and 2026.2.1 from the Maxon App | 2023.2, and 2027.1.1 from the Maxon App |
| Bottles | 67.12 and 67.13 (Flatpak) | 67.12 (Flatpak) |
| Wine runner | soda-11.0-10 → `soda-11.0-10-zbrush`, `soda-11.0-10-maxon` | soda-11.0-10 → `soda-11.0-10-zbrush`, `soda-11.0-10-maxon` |
| DXVK / VKD3D-Proton | 3.1.1 / 3.0.1 | 3.1.1 / 3.1 |
| Synchronization | fsync | fsync |
| Installed with | 2023.2: `install.sh`; Maxon App and 2026.2.1: the setup window, from scratch | the setup window, from scratch |
| What was tested | 2023.2: daily work; Maxon App: setup, sign-in and license; 2026.2.1: rotating, pen pressure, saving, Decimation Master | 2023.2: the setup from scratch, and that ZBrush starts and asks for its license; 2027.1.1: installed from the Maxon App and tested in use |

**Wacom** should work as well, because the bugs are in Wine's generic tablet code, but it hasn't been tested. RHEL itself, AlmaLinux and KDE haven't been tested either. Wayland (XWayland) and other distros aren't supported. In the setup window, installing Flatpak (it was already there on both computers) and installing Bottles for *Everyone* haven't been tried on a real system yet.

## Credits

The penguin in the setup window is Tux, by Larry Ewing (lewing@isc.tamu.edu) and The GIMP. ZBrush's icon isn't in this package; the window takes it from your installed ZBrush. ZBrush is a trademark of Maxon, and this project has nothing to do with Maxon.

## Good to know

- **Bottles can't see all your folders.** By default the Bottles Flatpak has no access to Documents, Downloads or the Desktop, so double-clicking a ZBrush file there only shows a notification. Give it access to a folder in the setup window (*Folders ZBrush can use*), with Flatseal, or e.g. `flatpak override --user --filesystem=xdg-documents com.usebottles.bottles`. Open and Save inside ZBrush work everywhere. Every program in Bottles can use the folders you allow. In a folder Bottles can't see, a file saved without its extension used to end up hidden as `.xdp-NAME.ztl-XXXX` in that folder; now the dialog asks you to save once more with the full name. If you miss a file from an earlier version, press Ctrl+H in the folder and rename it.
- ***"WinTab: Tablet Services Not Available"*** at start only means that no pen tablet is connected. Click OK.

## Known limitations

- **Maxon App, license:** if you install the Maxon App again from scratch, you have to assign your license to this PC again. Installing or updating ZBrush inside the same Maxon App is not affected. Release the license in the old Maxon App before you delete it.
- **Maxon App, start:** the desktop can stutter for a few seconds while the Maxon App's window opens. After that it's smooth.
- **Maxon App, download size:** the window can show 0 MB while ZBrush is being downloaded. The Maxon App shows the real progress.
- **Maxon App, version:** tested with Maxon App 2027.1.1 and ZBrush 2026.2.1 (Workstation) and 2027.1.1 (Lenovo T495). 2024 and 2025 haven't been tried. Other versions are allowed, but the window tells you they weren't tested. A Maxon App update can need new fixes.
- X11 only, and made for the RHEL 9 family (see the top of this page).
- The open dialog starts in *Recent* instead of the last folder (the GNOME portal on older systems ignores the start folder).
- The patches only work with **soda-11.0-10**. Other runners are refused (the script checks).
- Only one ZBrush at a time, and only if you start it through the handler (see *Start ZBrush only once*).
