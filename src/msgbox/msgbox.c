/*
 * GNOME message boxes: MessageBoxW / MessageBoxA calls are answered by tbmsgbox.py (libadwaita),
 * with Wine's message box as the fallback when that can't run.
 *
 * toolbag.exe imports them normally, so only its import table is pointed at the hooks. ZBrush.exe
 * finds its Windows functions at run time (it is packed), so there the entry points of user32's
 * MessageBoxA/W/ExA/ExW themselves jump to the hooks; Wine's MessageBoxIndirectA/W, which those
 * call internally, stay untouched and serve as the fallback.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <string.h>

typedef LONG (CDECL *spawnvp_fn)(char *const argv[], int wait);
typedef char *(CDECL *get_unix_fn)(const WCHAR *dos);
typedef int (WINAPI *msgboxw_fn)(HWND, LPCWSTR, LPCWSTR, UINT);
typedef int (WINAPI *msgboxa_fn)(HWND, LPCSTR, LPCSTR, UINT);

static HINSTANCE self;
static msgboxw_fn real_MessageBoxW;
static msgboxa_fn real_MessageBoxA;
static BOOL inline_hooks;   /* user32's entry points are patched: fall back through MessageBoxIndirect */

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

static char *to_utf8(const WCHAR *s)
{
    int len;
    char *r;
    if (!s) s = L"";
    len = WideCharToMultiByte(CP_UTF8, 0, s, -1, NULL, 0, NULL, NULL);
    if (!(r = HeapAlloc(GetProcessHeap(), 0, len))) return NULL;
    WideCharToMultiByte(CP_UTF8, 0, s, -1, r, len, NULL, NULL);
    return r;
}

/* the message box types the helper can show; anything else stays with Wine */
static BOOL supported(UINT type)
{
    if ((type & MB_TYPEMASK) > MB_CANCELTRYCONTINUE) return FALSE;
    if (type & (MB_HELP | MB_SERVICE_NOTIFICATION | MB_DEFAULT_DESKTOP_ONLY)) return FALSE;
    if ((type & MB_ICONMASK) > MB_ICONASTERISK) return FALSE;     /* MB_USERICON */
    if (GetEnvironmentVariableA("TBMSGBOX_DISABLE", NULL, 0) > 0) return FALSE;
    return TRUE;
}

/* Returns the button id, or 0 when the helper could not be used. */
static int gnome_msgbox(HWND owner, const WCHAR *text, const WCHAR *caption, UINT type)
{
    static spawnvp_fn spawnvp;
    WCHAR script[MAX_PATH], tmpdir[MAX_PATH], out[MAX_PATH], started_file[MAX_PATH + 8], *p;
    char *argv[32], parent[32], buttons[8], icon[8], def[8];
    char *script_u = NULL, *out_u = NULL, *title_u = NULL, *text_u = NULL;
    HWND top = NULL;
    BOOL disabled = FALSE;
    int argc = 0, ret = 0;
    FILE *f;

    if (!supported(type)) return 0;
    if (!spawnvp) spawnvp = (spawnvp_fn)GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "__wine_unix_spawnvp");
    if (!spawnvp) return 0;

    GetModuleFileNameW(self, script, MAX_PATH);
    if (!(p = wcsrchr(script, '\\'))) return 0;
    lstrcpyW(p + 1, L"tbmsgbox.py");
    if (GetFileAttributesW(script) == INVALID_FILE_ATTRIBUTES) return 0;
    GetTempPathW(MAX_PATH, tmpdir);
    swprintf(out, MAX_PATH, L"%lstbmsgbox-%lu-%lu.txt", tmpdir, GetCurrentProcessId(), GetTickCount());
    DeleteFileW(out);
    swprintf(started_file, MAX_PATH + 8, L"%ls.started", out);
    if (!(script_u = unix_path(script)) || !(out_u = unix_path(out))) goto done;
    if (!(title_u = to_utf8(caption ? caption : L"Error")) || !(text_u = to_utf8(text))) goto done;

    if (owner) top = GetAncestor(owner, GA_ROOT);
    if (!top && !(type & (MB_SYSTEMMODAL | MB_TASKMODAL))) top = GetActiveWindow();
    parent[0] = 0;
    if (top) sprintf(parent, "%lx", (unsigned long)(ULONG_PTR)GetPropA(top, "__wine_x11_whole_window"));
    sprintf(buttons, "%u", (unsigned)(type & MB_TYPEMASK));
    sprintf(icon, "%u", (unsigned)(type & MB_ICONMASK));
    sprintf(def, "%u", (unsigned)((type & MB_DEFMASK) >> 8));

    argv[argc++] = "/usr/bin/env";
    argv[argc++] = "-u";
    argv[argc++] = "LD_LIBRARY_PATH";
    argv[argc++] = "-u";
    argv[argc++] = "LD_PRELOAD";
    argv[argc++] = "/usr/bin/python3";
    argv[argc++] = script_u;
    argv[argc++] = "--out";
    argv[argc++] = out_u;
    argv[argc++] = "--title";
    argv[argc++] = title_u;
    argv[argc++] = "--text";
    argv[argc++] = text_u;
    argv[argc++] = "--buttons";
    argv[argc++] = buttons;
    argv[argc++] = "--icon";
    argv[argc++] = icon;
    argv[argc++] = "--default";
    argv[argc++] = def;
    if (parent[0] && strcmp(parent, "0"))
    {
        argv[argc++] = "--parent";
        argv[argc++] = parent;
    }
    argv[argc] = NULL;
    if (spawnvp(argv, 0)) goto done;

    /* modal like the real one: owner disabled, its messages (and Toolbag's rendering) keep going */
    if (top && IsWindowEnabled(top))
    {
        EnableWindow(top, FALSE);
        disabled = TRUE;
    }
    {
        DWORD start = GetTickCount();
        BOOL started = FALSE;
        for (;;)
        {
            MSG msg;
            if (GetFileAttributesW(out) != INVALID_FILE_ATTRIBUTES) break;
            /* the helper marks that it is running; if python could not even start, give up */
            if (!started && GetTickCount() - start > 8000)
            {
                if (GetFileAttributesW(started_file) == INVALID_FILE_ATTRIBUTES) break;
                started = TRUE;
            }
            while (PeekMessageW(&msg, 0, 0, 0, PM_REMOVE))
            {
                if (msg.message == WM_QUIT)
                {
                    PostQuitMessage((int)msg.wParam);
                    goto wait_done;
                }
                TranslateMessage(&msg);
                DispatchMessageW(&msg);
            }
            MsgWaitForMultipleObjects(0, NULL, FALSE, 50, QS_ALLINPUT);
        }
    }
wait_done:
    if (disabled)
    {
        EnableWindow(top, TRUE);
        SetForegroundWindow(top);
    }
    if ((f = _wfopen(out, L"r")))
    {
        if (fscanf(f, "%d", &ret) != 1) ret = 0;
        fclose(f);
        DeleteFileW(out);
    }
    DeleteFileW(started_file);

done:
    HeapFree(GetProcessHeap(), 0, script_u);
    HeapFree(GetProcessHeap(), 0, out_u);
    HeapFree(GetProcessHeap(), 0, title_u);
    HeapFree(GetProcessHeap(), 0, text_u);
    return ret;
}

static int wine_msgboxW(HWND owner, LPCWSTR text, LPCWSTR caption, UINT type, WORD lang)
{
    MSGBOXPARAMSW params = { sizeof(params), owner, 0, text, caption, type, NULL, 0, NULL, lang };
    if (!inline_hooks) return real_MessageBoxW(owner, text, caption, type);
    return MessageBoxIndirectW(&params);
}

static int wine_msgboxA(HWND owner, LPCSTR text, LPCSTR caption, UINT type, WORD lang)
{
    MSGBOXPARAMSA params = { sizeof(params), owner, 0, text, caption, type, NULL, 0, NULL, lang };
    if (!inline_hooks) return real_MessageBoxA(owner, text, caption, type);
    return MessageBoxIndirectA(&params);
}

static int WINAPI hook_MessageBoxW(HWND owner, LPCWSTR text, LPCWSTR caption, UINT type)
{
    int r = gnome_msgbox(owner, text, caption, type);
    return r ? r : wine_msgboxW(owner, text, caption, type, 0);
}

static int WINAPI hook_MessageBoxExW(HWND owner, LPCWSTR text, LPCWSTR caption, UINT type, WORD lang)
{
    int r = gnome_msgbox(owner, text, caption, type);
    return r ? r : wine_msgboxW(owner, text, caption, type, lang);
}

static WCHAR *to_wide(const char *s)
{
    int len;
    WCHAR *r;
    if (!s) return NULL;
    len = MultiByteToWideChar(CP_ACP, 0, s, -1, NULL, 0);
    if (!(r = HeapAlloc(GetProcessHeap(), 0, len * sizeof(WCHAR)))) return NULL;
    MultiByteToWideChar(CP_ACP, 0, s, -1, r, len);
    return r;
}

static int WINAPI hook_MessageBoxExA(HWND owner, LPCSTR text, LPCSTR caption, UINT type, WORD lang)
{
    WCHAR *textW = to_wide(text), *captionW = to_wide(caption);
    int r = gnome_msgbox(owner, textW, captionW, type);
    HeapFree(GetProcessHeap(), 0, textW);
    HeapFree(GetProcessHeap(), 0, captionW);
    return r ? r : wine_msgboxA(owner, text, caption, type, lang);
}

static int WINAPI hook_MessageBoxA(HWND owner, LPCSTR text, LPCSTR caption, UINT type)
{
    return hook_MessageBoxExA(owner, text, caption, type, 0);
}

/* Makes the start of 'target' jump to 'hook': mov rax, hook; jmp rax (12 bytes). */
static BOOL inline_hook(void *target, void *hook)
{
    BYTE code[12] = { 0x48, 0xb8, 0, 0, 0, 0, 0, 0, 0, 0, 0xff, 0xe0 };
    DWORD old;
    if (!target) return FALSE;
    memcpy(code + 2, &hook, sizeof(hook));
    if (!VirtualProtect(target, sizeof(code), PAGE_EXECUTE_READWRITE, &old)) return FALSE;
    memcpy(target, code, sizeof(code));
    VirtualProtect(target, sizeof(code), old, &old);
    FlushInstructionCache(GetCurrentProcess(), target, sizeof(code));
    return TRUE;
}

/* Points toolbag.exe's imports of user32!MessageBoxW/A at the hooks. */
void install_msgbox_hooks(HINSTANCE inst)
{
    BYTE *base = (BYTE *)GetModuleHandleW(NULL);
    IMAGE_DOS_HEADER *dos = (IMAGE_DOS_HEADER *)base;
    IMAGE_NT_HEADERS *nt;
    IMAGE_DATA_DIRECTORY *dir;
    IMAGE_IMPORT_DESCRIPTOR *desc;
    HMODULE user32 = GetModuleHandleW(L"user32.dll");
    WCHAR exe[MAX_PATH], *name;

    self = inst;
    GetModuleFileNameW(NULL, exe, MAX_PATH);
    name = wcsrchr(exe, '\\');
    name = name ? name + 1 : exe;
    if (!user32 || dos->e_magic != IMAGE_DOS_SIGNATURE) return;
    real_MessageBoxW = (msgboxw_fn)GetProcAddress(user32, "MessageBoxW");
    real_MessageBoxA = (msgboxa_fn)GetProcAddress(user32, "MessageBoxA");
    if (!real_MessageBoxW || !real_MessageBoxA) return;
    if (GetEnvironmentVariableA("TBMSGBOX_DISABLE", NULL, 0) > 0) return;

    if (!lstrcmpiW(name, L"zbrush.exe"))
    {
        inline_hooks = TRUE;
        inline_hook((void *)real_MessageBoxW, (void *)hook_MessageBoxW);
        inline_hook((void *)real_MessageBoxA, (void *)hook_MessageBoxA);
        inline_hook((void *)GetProcAddress(user32, "MessageBoxExW"), (void *)hook_MessageBoxExW);
        inline_hook((void *)GetProcAddress(user32, "MessageBoxExA"), (void *)hook_MessageBoxExA);
        return;
    }
    if (lstrcmpiW(name, L"toolbag.exe")) return;

    nt = (IMAGE_NT_HEADERS *)(base + dos->e_lfanew);
    dir = &nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    if (!dir->VirtualAddress) return;
    for (desc = (IMAGE_IMPORT_DESCRIPTOR *)(base + dir->VirtualAddress); desc->Name; desc++)
    {
        IMAGE_THUNK_DATA *iat;
        if (lstrcmpiA((char *)(base + desc->Name), "user32.dll")) continue;
        for (iat = (IMAGE_THUNK_DATA *)(base + desc->FirstThunk); iat->u1.Function; iat++)
        {
            void *target = NULL;
            DWORD old;
            if ((void *)iat->u1.Function == (void *)real_MessageBoxW) target = (void *)hook_MessageBoxW;
            else if ((void *)iat->u1.Function == (void *)real_MessageBoxA) target = (void *)hook_MessageBoxA;
            if (!target) continue;
            if (VirtualProtect(&iat->u1.Function, sizeof(void *), PAGE_READWRITE, &old))
            {
                iat->u1.Function = (ULONG_PTR)target;
                VirtualProtect(&iat->u1.Function, sizeof(void *), old, &old);
            }
        }
    }
}
