#!/bin/bash
# Starts a program inside the ALREADY RUNNING session of the bottle: Bottles runs every start in its own sandbox with its
# own Wine server, and two of them on one bottle break each other.
# usage: BOTTLE=.. RUNNER=.. in-session.sh "Folder in Program Files" program.exe [file]
B=$HOME/.var/app/com.usebottles.bottles/data/bottles; P=$B/bottles/$BOTTLE; R=$B/runners/$RUNNER
M=
for p in $(pgrep -x 'Maxon.exe|ZBrush.exe'); do tr '\0' '\n' </proc/$p/environ 2>/dev/null | grep -qxF "WINEPREFIX=$P" && M=$p && break; done
[ -n "$M" ] || { echo "nothing is running in $BOTTLE"; exit 3; }
L=$(flatpak ps --columns=instance,pid); p=$M; I=
while [ "${p:-1}" -gt 1 ]; do I=$(echo "$L" | awk -v x=$p '$2==x{print $1}'); [ -n "$I" ] && break; p=$(awk '{print $4}' /proc/$p/stat); done
[ -n "$I" ] || { echo "sandbox not found"; exit 3; }
g(){ tr '\0' '\n' </proc/$M/environ | sed -n "s/^$1=//p" | head -1; }
exec flatpak enter "$I" env WINEPREFIX="$P" WINEFSYNC="$(g WINEFSYNC)" WINEDEBUG=fixme-all,err+all DISPLAY="$(g DISPLAY)" XAUTHORITY="$(g XAUTHORITY)" \
  LANG="$(g LANG)" LC_ALL="$(g LC_ALL)" HOME="$HOME" XDG_RUNTIME_DIR="$(g XDG_RUNTIME_DIR)" DBUS_SESSION_BUS_ADDRESS="$(g DBUS_SESSION_BUS_ADDRESS)" XDG_CACHE_HOME="$(g XDG_CACHE_HOME)" XDG_DATA_DIRS="$(g XDG_DATA_DIRS)" \
  LD_LIBRARY_PATH="$(g LD_LIBRARY_PATH)" PATH="$(g PATH)" WINEDLLOVERRIDES="$(g WINEDLLOVERRIDES)" \
  bash -c 'cd "$1" && shift && exec "$@"' x "$P/drive_c/Program Files/$1" "$R/bin/wine" "${@:2}" >"$P/in-session.log" 2>&1
