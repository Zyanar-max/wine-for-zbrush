/*
 * Two window fixes for Toolbag under Wine + GNOME (X11), done from inside the process.
 *
 * 1. Size after minimize. Toolbag "maximizes" its main window by itself (a plain window the
 *    size of the work area). While it is minimized, GNOME resizes it (to 2560x1350 on a 4K
 *    screen) and Wine passes that on when it is restored, so Toolbag comes back small, stuck
 *    in the corner. On restore we put back the size and position it had before.
 *
 * 2. Hidden windows left on screen. Toolbag shows some windows and hides them a few ms later.
 *    Wine asks GNOME to unmap them before GNOME has finished mapping them, the request gets
 *    lost, and the window stays on screen as an empty black box. A small helper
 *    (tbwmfix.py) unmaps the X windows of Toolbag's hidden windows that are still mapped.
 *    It runs once after start and after each restore.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <string.h>

typedef LONG (CDECL *spawnvp_fn)(char *const argv[], int wait);
typedef char *(CDECL *get_unix_fn)(const WCHAR *dos);

static HINSTANCE self;
static HWND main_hwnd;          /* Toolbag's main window, once seen */
static RECT last_rect;          /* its last rect while not minimized */
static BOOL was_iconic;
static BOOL have_rect;

static char *unix_path(const WCHAR *dos)
{
    static get_unix_fn get_unix;
    char *p, *r;
    if (!get_unix) get_unix = (get_unix_fn)GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "wine_get_unix_file_name");
    if (!get_unix || !(p = get_unix(dos))) return NULL;
    r = HeapAlloc(GetProcessHeap(), 0, strlen(p) + 1);
    if (r) strcpy(r, p);
    HeapFree(GetProcessHeap(), 0, p);
    return r;
}

struct hidden
{
    char ids[64][20];
    int count;
};

static BOOL CALLBACK collect_hidden(HWND hwnd, LPARAM lparam)
{
    struct hidden *h = (struct hidden *)lparam;
    DWORD pid;
    ULONG_PTR xid;

    GetWindowThreadProcessId(hwnd, &pid);
    if (pid != GetCurrentProcessId() || IsWindowVisible(hwnd)) return TRUE;
    if (!(xid = (ULONG_PTR)GetPropA(hwnd, "__wine_x11_whole_window"))) return TRUE;
    if (h->count < (int)ARRAYSIZE(h->ids)) sprintf(h->ids[h->count++], "%lx", (unsigned long)xid);
    return TRUE;
}

/* Starts tbwmfix.py for the X windows of all hidden Toolbag windows; it unmaps the mapped ones. */
static void unmap_hidden_windows(void)
{
    static spawnvp_fn spawnvp;
    struct hidden h;
    WCHAR script[MAX_PATH], *p;
    char *argv[80], *script_u;
    int argc = 0, i;

    if (GetEnvironmentVariableA("TBWMFIX_DISABLE", NULL, 0) > 0) return;
    if (!spawnvp) spawnvp = (spawnvp_fn)GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "__wine_unix_spawnvp");
    if (!spawnvp) return;
    h.count = 0;
    EnumWindows(collect_hidden, (LPARAM)&h);
    if (!h.count) return;
    GetModuleFileNameW(self, script, MAX_PATH);
    if (!(p = wcsrchr(script, '\\'))) return;
    lstrcpyW(p + 1, L"tbwmfix.py");
    if (GetFileAttributesW(script) == INVALID_FILE_ATTRIBUTES) return;
    if (!(script_u = unix_path(script))) return;

    argv[argc++] = "/usr/bin/env";
    argv[argc++] = "-u";
    argv[argc++] = "LD_LIBRARY_PATH";
    argv[argc++] = "-u";
    argv[argc++] = "LD_PRELOAD";
    argv[argc++] = "/usr/bin/python3";
    argv[argc++] = script_u;
    for (i = 0; i < h.count; i++) argv[argc++] = h.ids[i];
    argv[argc] = NULL;
    spawnvp(argv, 0);
    HeapFree(GetProcessHeap(), 0, script_u);
}

static VOID CALLBACK cleanup_timer(HWND hwnd, UINT msg, UINT_PTR id, DWORD time)
{
    KillTimer(hwnd, id);
    unmap_hidden_windows();
}

static BOOL restoring;

/* runs a moment after a restore, once Toolbag has handled the size GNOME gave it */
static VOID CALLBACK restore_timer(HWND hwnd, UINT msg, UINT_PTR id, DWORD time)
{
    RECT r;

    KillTimer(hwnd, id);
    if (main_hwnd && have_rect && !IsIconic(main_hwnd) && GetWindowRect(main_hwnd, &r) && !EqualRect(&r, &last_rect))
    {
        RECT keep = last_rect;
        restoring = FALSE;
        SetWindowPos(main_hwnd, NULL, keep.left, keep.top, keep.right - keep.left, keep.bottom - keep.top,
                     SWP_NOZORDER | SWP_NOACTIVATE);
    }
    restoring = FALSE;
    SetTimer(NULL, 0, 500, cleanup_timer);
}

static BOOL is_main_window(HWND hwnd)
{
    RECT r;

    if (main_hwnd) return hwnd == main_hwnd;
    /* the first visible, unowned top-level window that is bigger than a splash screen */
    if (GetParent(hwnd) || GetWindow(hwnd, GW_OWNER) || !IsWindowVisible(hwnd)) return FALSE;
    GetWindowRect(hwnd, &r);
    if (r.right - r.left < 1000 || r.bottom - r.top < 500) return FALSE;
    main_hwnd = hwnd;
    /* first cleanup a little after start, when the start-up windows have come and gone */
    SetTimer(NULL, 0, 4000, cleanup_timer);
    return TRUE;
}

static LRESULT CALLBACK hook_proc(int code, WPARAM wparam, LPARAM lparam)
{
    CWPRETSTRUCT *m = (CWPRETSTRUCT *)lparam;

    if (code == HC_ACTION && m && m->message == WM_WINDOWPOSCHANGED && is_main_window(m->hwnd))
    {
        if (IsIconic(m->hwnd)) was_iconic = TRUE;
        else if (was_iconic)
        {
            was_iconic = FALSE;
            if (GetEnvironmentVariableA("TBWMFIX_DISABLE", NULL, 0) <= 0)
            {
                restoring = TRUE;
                SetTimer(NULL, 0, 50, restore_timer);
            }
        }
        else if (!restoring)
        {
            GetWindowRect(m->hwnd, &last_rect);
            have_rect = TRUE;
        }
    }
    return CallNextHookEx(NULL, code, wparam, lparam);
}

void install_wm_fixes(HINSTANCE inst)
{
    WCHAR exe[MAX_PATH], *name;

    self = inst;
    GetModuleFileNameW(NULL, exe, MAX_PATH);
    name = wcsrchr(exe, '\\');
    if (lstrcmpiW(name ? name + 1 : exe, L"toolbag.exe")) return;
    /* DllMain runs on the main thread, which owns Toolbag's windows */
    SetWindowsHookExW(WH_CALLWNDPROCRET, hook_proc, NULL, GetCurrentThreadId());
}
