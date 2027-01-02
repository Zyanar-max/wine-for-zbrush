# How to set up ZBrush on Linux

**English** | [Magyar](SETUP_HU.md) | [Polski](SETUP_PL.md)

[← Back to the main page](../README.md)

This guide installs ZBrush from the **Maxon App**. You only click; no terminal needed.

**Before you start, you need:**

- Rocky Linux 9, or another system from the RHEL 9 family, with an **X11** session (at login: the gear, then X11 / Xorg)
- **your own valid ZBrush license** and your Maxon account
- the **Windows** version of the Maxon App, from [Maxon's own page](https://www.maxon.net/en/downloads)
- the **[latest release](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)** of this package, unpacked. Download it only from this GitHub page; [how to check the zip](DETAILS.md#is-the-zip-the-original-one)

The window is in English or Hungarian; you can switch at the top left.

## 1. Start the setup

Open the unpacked folder and double-click **Install Wine for ZBrush**.

<img src="setup/01-start-the-setup.png" alt="The unpacked folder, the file to double-click is marked" width="620">

**If the double-click does nothing,** try these, in this order:

1. **Allow it to run:** right-click **Install Wine for ZBrush** → *Properties* → *Permissions* → turn on *Allow executing file as program*. Then double-click it again.
2. **Start `setup.sh` instead,** it opens the same window:
   - in *Files* (GNOME): right-click `setup.sh` → *Run as a Program*
   - in *Nemo*: double-click `setup.sh` → *Run in Terminal*
3. **From a terminal:** right-click an empty spot in the folder → *Open in Terminal*, type this and press Enter:
   ```sh
   sh setup.sh
   ```

If a terminal window opened, leave it open until the installation is done.

## 2. Choose the Maxon App

If Bottles or Flatpak is missing, the setup installs it first (Flatpak asks for your password, and Bottles is a big download). For Bottles you choose *Only me* (no password) or *Everyone* on this computer.

Next to **With the Maxon App**, click **Continue…**

<img src="setup/02-setup-window.png" alt="The first page of the setup window" width="420">

**Already have ZBrush in Bottles?** The setup finds it and lists it, but doesn't touch it. Something only happens to it if you click the button or the trash next to it. The new ZBrush goes into its own, separate bottle.

**What is what in this window:**

| This computer | What it does |
|---|---|
| **Bottles** | Shows that Bottles, the program that runs ZBrush, is installed |
| **SELinux** | The built-in protection of the RHEL family (RHEL, Rocky Linux, AlmaLinux). Checks whether it blocks Wine. If it does, *Allow…* fixes it (asks for your password). Other distros can have a different one, e.g. Ubuntu has AppArmor; the setup doesn't check that, and Ubuntu isn't supported |
| **Memory limit** | If it's low, ZBrush can crash with big models. *Set…* raises it (asks for your password). It uses up no RAM |
| **X11** | Checks your session. On Wayland it only warns you |
| **Free disk space** | About 15 GB is recommended |

| ZBrush already in Bottles | What it does |
|---|---|
| **Repair** | Puts the Wine fixes on that ZBrush again, e.g. after a Bottles update. If it has no fixes yet, the button says *Apply fixes* |
| **Trash** | Removes only the fixes, the menu entry and the icons. ZBrush and your files stay |

| New ZBrush | What it does |
|---|---|
| **With the Maxon App** | This guide: you sign in to the Maxon App and install ZBrush from it |
| **With ZBrush's own installer** | If you have a ZBrush installer (`.exe`) from Maxon: [see below](#with-zbrushs-own-installer) |

| Settings | What it does |
|---|---|
| **Wait longer before "not responding"** | GNOME waits 20 seconds instead of 5 before it says that a program isn't responding. For all programs |
| **Folders ZBrush can use** | Which of your folders Bottles may see. For all programs in Bottles: [see below](#folders-zbrush-can-use) |

### Folders ZBrush can use

This applies to both ways: to a ZBrush from the Maxon App and to one installed with its own installer. Set this now if your models are in one of these folders. You can also do it at the end of the installation.

*Choose…* on the first page (or the button on the last page) opens a list. Switch Desktop, Documents, Downloads and Pictures on or off, or add your own folder, then click *Save*. At first nothing is added. What is on can be read, changed and deleted by every program in Bottles, not only by ZBrush. Network drives (NAS), your whole home folder, hidden folders and system folders can't be added. You can come back and change it any time.

## 3. Download the Maxon App and choose the file

> **Download the Maxon App only from the official source.** You need the **Windows** version. Don't use a copy from anywhere else: the setup can't check whether a file is genuine; it only recognises the tested version.

Click **Choose…** and pick the Maxon App's `.exe`, wherever you saved it. Then click **Install**. Nothing starts before that.

<img src="setup/03-maxon-app-setup.png" alt="The Maxon App page of the setup window" width="420">

**What will happen, in detail:**

| # | Step | What it does | Your part |
|---|---|---|---|
| 1 | **A separate copy of Wine** | Wine is what runs Windows programs on Linux. If the needed version (soda-11.0-10) is missing, it's downloaded through Bottles. The setup makes its own copy of it, called `soda-11.0-10-maxon`, and puts the Wine patches only on this copy. The original and your other programs' Wine stay as they are | Nothing |
| 2 | **A separate bottle: Maxon** | A bottle is a closed folder that looks like a small Windows to the programs in it. The Maxon App and ZBrush go in here. Your other bottles, and a ZBrush in them, are not touched | Nothing, about a minute |
| 3 | **Microsoft WebView2** | The Maxon App's window is really a web page, and WebView2 draws it. It's downloaded from microsoft.com (about 300 MB) and installed into this bottle only. Without it, Maxon's installer stops halfway | Nothing |
| 4 | **Maxon App** | Maxon's own installer starts from the file you chose. The setup doesn't change it | You click through it (step 4) |
| 5 | **Menu entries** | *Maxon App* and *Maxon App: repair or remove* appear in the app menu. They start a copy of this program in `~/.local/share/wine-for-zbrush`, so you can delete the downloaded folder later | Nothing |
| 6 | **Wine fixes** | Helper files and settings in this bottle: the window doesn't stay white, sign-in and license work, pen pressure, your desktop's own file chooser. None of Maxon's files is changed. The window lists each fix and what it did | Nothing |
| 7 | **ZBrush** | Not installed by the setup, but by you, in the Maxon App. When it's done, a window opens by itself and puts the fixes on ZBrush too | You install it (step 7) |

If something goes wrong halfway, you can start it again: the setup removes its own unfinished `Maxon` bottle and begins from the start.

## 4. Click through Maxon's installer

Maxon's own installer opens. Click **Next** until it starts copying.

<img src="setup/04-maxon-installer.png" alt="Maxon's own installer" width="700">

*"Install service with elevated rights" is ticked in the picture. Maxon's own text says it's normally not needed.*

<img src="setup/05-maxon-installer-progress.png" alt="Maxon's installer copies its files" width="700">

At the end click **Finish**. If the Maxon App opens already now, the setup closes it again, because the Wine fixes come after this.

<img src="setup/06-maxon-installer-finished.png" alt="The last page of Maxon's installer" width="700">

## 5. Start the Maxon App

The setup puts the fixes on and lists each of them. Click **Start the Maxon App**.

<img src="setup/07-maxon-app-ready.png" alt="The Maxon App is ready" width="700">

## 6. Sign in

Sign in with your own Maxon account. This is Maxon's own page; this package doesn't handle your password.

<img src="setup/08-sign-in.png" alt="Maxon's sign-in page" width="700">

## 7. Install ZBrush

Click **Install** next to ZBrush. The small arrow beside it is for choosing another version.

<img src="setup/09-install-zbrush.png" alt="ZBrush in the Maxon App, with the Install button" width="700">

A second window opens by itself and shows what happens. You control the installation in the Maxon App. The window can show 0 MB during the download; the Maxon App shows the real progress.

<img src="setup/10-zbrush-downloading.png" alt="ZBrush is being downloaded" width="800">

When it says **ZBrush is ready**, the fixes are on. In the Maxon App you can see whether your license is assigned to this computer.

<img src="setup/11-zbrush-ready.png" alt="ZBrush is ready" width="800">

## 8. Start ZBrush

Start it from the app menu, the dock or the Maxon App. Then turn on **Preferences → Tablet → Use Tablet**, otherwise the pen has no pressure.

Updates work the same way: update ZBrush in the Maxon App, and the window puts the fixes on again.

---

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

## Repair or remove

*Maxon App: repair or remove* in the app menu. *Repair* works in the same bottle, so your license stays. *Remove* takes away the menu entries, the icons and this program; the bottle with the Maxon App and ZBrush stays until you delete it in Bottles.

A ZBrush you already have in another bottle is not touched, and it keeps the double-click on ZBrush files. If you have none, the ZBrush from the Maxon App gets it.

The setup window also finds a ZBrush you already have in Bottles, and can **repair** it (e.g. after a Bottles update) or **remove** the fixes.

## With ZBrush's own installer

If you have ZBrush's own installer (`.exe`), choose **With ZBrush's own installer** on the first page. The window downloads the right Wine version, creates a bottle, installs Visual C++, opens ZBrush's own installer for you to click through, and applies the [fixes](../README.md#zbrush-problems-and-their-fixes). A list shows how each fix went.

## If something goes wrong

- The first page also checks your computer. If SELinux would block Wine, *Allow…* fixes it; if the memory limit is low, *Set…* raises it. Both ask for your password.
- If something goes wrong, the log is `~/.cache/wine-for-zbrush-setup.log`.
- [Known limitations](DETAILS.md#known-limitations)
