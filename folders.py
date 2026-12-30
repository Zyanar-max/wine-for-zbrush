"""Which folders of the computer Bottles (so ZBrush, too) can use. Only the user's own Flatpak setting for Bottles is
changed ("flatpak override --user"), and only after a click on Save. Nothing inside the folders is read or written.

Network drives (NAS) are never given to Bottles. They are recognised from the system's own lists of drives, so the
drive itself isn't even looked at: a sleeping NAS would only wake up, or hang everything."""
import os, re, subprocess

USUAL = (('xdg-desktop', 'DESKTOP'), ('xdg-documents', 'DOCUMENTS'), ('xdg-download', 'DOWNLOAD'), ('xdg-pictures', 'PICTURES'))
LOCAL = {'ext2', 'ext3', 'ext4', 'xfs', 'btrfs', 'f2fs', 'zfs', 'bcachefs', 'jfs', 'reiserfs', 'vfat', 'msdos', 'exfat', 'ntfs', 'ntfs3',
         'ntfs-3g', 'fuseblk', 'hfsplus', 'udf', 'iso9660', 'tmpfs', 'overlay', 'auto', 'none', 'swap', 'fuse.mergerfs'}
SYSTEM = ('/bin', '/boot', '/dev', '/etc', '/lib', '/lib32', '/lib64', '/opt', '/proc', '/root', '/run', '/sbin', '/srv', '/sys', '/tmp', '/usr', '/var')
WHOLE = ('/', '/home', '/mnt', '/media', '/run/media')


def unescape(s):
    return re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), s)


def inside(path, top):
    return path == top or path.startswith(top.rstrip('/') + '/')


def network_drives(mountinfo='/proc/self/mountinfo', fstab='/etc/fstab'):
    """Where drives are mounted that aren't on this computer, or could be: anything that is not a known local kind."""
    kinds = {}
    with open(mountinfo, encoding='utf-8', errors='surrogateescape') as f:
        for line in f:
            left, _, right = line.partition(' - ')
            kinds[unescape(left.split()[4])] = right.split()[0]          # the last one on the same place is on top
    try:
        with open(fstab, encoding='utf-8', errors='surrogateescape') as f: rows = [l.split() for l in f if not l.lstrip().startswith('#')]
    except OSError: rows = []
    for r in rows:
        if len(r) > 2 and r[1].startswith('/'):
            top = unescape(r[1]).rstrip('/') or '/'
            if r[2] not in LOCAL or kinds.get(top, 'autofs') == 'autofs': kinds[top] = r[2]      # a NAS that is off now, too
    hidden = ('/proc', '/sys', '/dev', '/run/credentials')
    return sorted(p for p, k in kinds.items() if k not in LOCAL and not any(inside(p, h) for h in hidden))


def real(path, drives):
    """Like os.path.realpath, but stops at a network drive before looking at it."""
    todo, now, links = [p for p in path.split('/') if p][::-1], '/', 0
    while todo:
        part = todo.pop()
        if part == '.': continue
        if part == '..': now = os.path.dirname(now); continue
        step = os.path.join(now, part)
        if any(inside(step, d) for d in drives): return os.path.join(step, *todo[::-1])
        try: target = os.readlink(step)
        except OSError: now = step; continue
        links += 1
        if links > 40: return step
        if target.startswith('/'): now = '/'
        todo += [p for p in target.split('/') if p][::-1]
    return now


def refused(path, drives=None):
    """Why Bottles must not get this folder: 'network', 'contains', 'whole', 'hidden', 'system', 'name', 'missing'; or None."""
    drives = network_drives() if drives is None else drives
    if not path.startswith('/') or re.search(r'[:;\\\x00-\x1f]', path): return 'name'          # Flatpak's own separators
    home = os.path.realpath(os.path.expanduser('~')); path = real(path, drives)
    if any(inside(path, d) for d in drives): return 'network'
    if inside(home, path) or path in WHOLE or os.path.dirname(path) == '/run/media': return 'whole'
    if any(inside(d, path) for d in drives): return 'contains'
    if inside(path, home):
        if os.path.relpath(path, home).startswith('.'): return 'hidden'
    elif not inside(path, '/run/media') and any(inside(path, s) for s in SYSTEM): return 'system'
    return None if os.path.isdir(path) else 'missing'


def flatpak(*args):
    return subprocess.run(['flatpak', *args], stdin=subprocess.DEVNULL, capture_output=True, text=True)


def usual():
    """{flatpak's name: path} of Desktop, Documents, Downloads and Pictures, where they exist."""
    out, home = {}, os.path.realpath(os.path.expanduser('~'))
    for name, var in USUAL:
        try: path = subprocess.run(['xdg-user-dir', var], capture_output=True, text=True).stdout.strip()
        except OSError: path = ''
        if path.startswith('/') and path.rstrip('/') != os.path.expanduser('~').rstrip('/') and path != home: out[name] = path.rstrip('/')
    return out


def given(app):
    """What the user's own setting gives to Bottles: [name], as Flatpak writes them."""
    for line in flatpak('override', '--user', '--show', app).stdout.splitlines():
        if line.startswith('filesystems='):
            return [re.sub(r':(ro|rw|create|reset)$', '', n) for n in line[12:].split(';') if n and not n.startswith('!')]
    return []


def path_of(name, known):
    if name.startswith('/'): return name.rstrip('/') or '/'
    if name in ('~', 'home'): return os.path.expanduser('~')
    if name.startswith('~/'): return os.path.expanduser(name).rstrip('/')
    if name in ('host', 'host-os', 'host-etc'): return '/'
    first, _, rest = name.partition('/')
    return os.path.join(known[first], rest).rstrip('/') if first in known else ''


def listing(app):
    """[{name, path, on, usual, why}]: the usual folders, then what the user has added. why: see refused()."""
    drives, known = network_drives(), usual(); rows = []
    for name, path in known.items():
        why = refused(path, drives)
        if why == 'missing': continue
        on = name in given(app) if why in ('network', 'contains') else flatpak('info', '--file-access=' + path, app).stdout.strip() == 'read-write'
        rows.append(dict(name=name, path=path, on=on, usual=True, why=why))
    for name in given(app):
        path = path_of(name, known)
        if name not in known and path not in known.values():
            rows.append(dict(name=name, path=path or name, on=True, usual=False, why=refused(path, drives) if path else None))
    return rows


def save(app, want):
    """want: {name: True or False}. Returns the names that did not become what the user wanted."""
    drives, known, args = network_drives(), usual(), []
    for name, on in want.items():
        path = path_of(name, known)
        if on:
            if path and refused(path, drives) is None: args.append('--filesystem=' + name)
        else:                                            # the same folder can be there under two names
            args += ['--nofilesystem=' + n for n in {name, *(g for g in given(app) if path and path_of(g, known) == path)}]
    if args: flatpak('override', '--user', *args, app)
    now = {r['name']: r['on'] for r in listing(app)}
    return [n for n, on in want.items() if now.get(n, False) != on]
