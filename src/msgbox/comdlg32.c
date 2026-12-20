/*
 * comdlg32.dll proxy for Marmoset Toolbag under Wine.
 *
 * Toolbag opens files with the old GetOpenFileNameW() dialog, which Wine draws itself
 * (the Windows 95 look). This DLL sits next to toolbag.exe, is loaded instead of Wine's
 * comdlg32 for toolbag.exe only (AppDefaults\toolbag.exe\DllOverrides), and answers
 * GetOpenFileNameW / GetSaveFileNameW with the newer IFileOpenDialog / IFileSaveDialog.
 * Those are registered to zbfiledlg.dll, which shows the desktop's own file chooser.
 *
 * Every other export, and every call it can't handle (hooks, templates, old-style
 * dialogs), goes unchanged to Wine's comdlg32.
 *
 * Toolbag loads this DLL at start, so it also sets up the GNOME message boxes (msgbox.c)
 * and two window fixes (wmfix.c).
 */
#define COBJMACROS
#define WINCOMMDLGAPI
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <commdlg.h>
#include <cderr.h>
#include <shobjidl.h>
#include <shlobj.h>
#include <stdio.h>
#include <stdarg.h>

static HMODULE real;
static HINSTANCE self;

void install_msgbox_hooks(HINSTANCE inst);
void install_wm_fixes(HINSTANCE inst);

/* filled in DllMain, used by the jump thunks in thunks.S */
#define FORWARD(name) void *ptr_##name;
#include "forward.h"
#undef FORWARD
static void *ptr_GetOpenFileNameW, *ptr_GetSaveFileNameW, *ptr_CommDlgExtendedError;

typedef BOOL (WINAPI *ofn_fn)(OPENFILENAMEW *);
typedef DWORD (WINAPI *err_fn)(void);

/* our own CommDlgExtendedError value, per thread, valid while 'ours' is set */
static DWORD tls_index = TLS_OUT_OF_INDEXES;

static void set_error(DWORD err)
{
    if (tls_index != TLS_OUT_OF_INDEXES) TlsSetValue(tls_index, (void *)(ULONG_PTR)(err | 0x80000000));
}

static void clear_error(void)
{
    if (tls_index != TLS_OUT_OF_INDEXES) TlsSetValue(tls_index, NULL);
}

static void trace(const char *fmt, ...)
{
    static int enabled = -1;
    WCHAR path[MAX_PATH], *p;
    FILE *f;
    va_list args;

    if (enabled < 0) enabled = GetEnvironmentVariableA("TBFILEDLG_DEBUG", NULL, 0) > 0;
    if (!enabled) return;
    GetSystemDirectoryW(path, MAX_PATH);
    if (!(p = path + lstrlenW(path)) || p - path > MAX_PATH - 20) return;
    lstrcpyW(p, L"\\tbfiledlg.log");
    if (!(f = _wfopen(path, L"a"))) return;
    va_start(args, fmt);
    vfprintf(f, fmt, args);
    va_end(args);
    fputc('\n', f);
    fclose(f);
}

/* "Name\0*.a;*.b\0Name\0*.c\0\0" -> filter specs */
static UINT parse_filters(const WCHAR *s, COMDLG_FILTERSPEC **out)
{
    COMDLG_FILTERSPEC *specs = NULL;
    UINT n = 0, cap = 0;

    *out = NULL;
    if (!s) return 0;
    while (*s)
    {
        const WCHAR *name = s, *spec = s + lstrlenW(s) + 1;
        if (!*spec) break;
        if (n == cap)
        {
            COMDLG_FILTERSPEC *tmp;
            cap = cap ? cap * 2 : 16;
            tmp = specs ? HeapReAlloc(GetProcessHeap(), 0, specs, cap * sizeof(*specs))
                        : HeapAlloc(GetProcessHeap(), 0, cap * sizeof(*specs));
            if (!tmp) break;
            specs = tmp;
        }
        specs[n].pszName = name;
        specs[n].pszSpec = spec;
        n++;
        s = spec + lstrlenW(spec) + 1;
    }
    *out = specs;
    return n;
}

static BOOL can_handle(const OPENFILENAMEW *ofn)
{
    if (!ofn || ofn->lStructSize < OPENFILENAME_SIZE_VERSION_400W) return FALSE;
    if (!ofn->lpstrFile || !ofn->nMaxFile) return FALSE;
    if (ofn->Flags & (OFN_ENABLEHOOK | OFN_ENABLETEMPLATE | OFN_ENABLETEMPLATEHANDLE)) return FALSE;
    /* old-style (non-explorer) multi-select uses a different result format */
    if ((ofn->Flags & OFN_ALLOWMULTISELECT) && !(ofn->Flags & OFN_EXPLORER)) return FALSE;
    if (GetEnvironmentVariableA("TBFILEDLG_DISABLE", NULL, 0) > 0) return FALSE;
    return TRUE;
}

static void set_initial_folder(IFileDialog *dlg, const OPENFILENAMEW *ofn)
{
    WCHAR dir[MAX_PATH], *p;
    IShellItem *item;

    dir[0] = 0;
    if (ofn->lpstrFile[0] && (p = wcsrchr(ofn->lpstrFile, '\\')) && p - ofn->lpstrFile < MAX_PATH)
        lstrcpynW(dir, ofn->lpstrFile, (int)(p - ofn->lpstrFile) + 1);
    else if (ofn->lpstrInitialDir && ofn->lpstrInitialDir[0])
        lstrcpynW(dir, ofn->lpstrInitialDir, MAX_PATH);
    if (!dir[0]) return;
    trace("  folder %ls", dir);
    if (SUCCEEDED(SHCreateItemFromParsingName(dir, NULL, &IID_IShellItem, (void **)&item)))
    {
        IFileDialog_SetFolder(dlg, item);
        IShellItem_Release(item);
    }
}

/* Writes the selected paths into ofn the way GetOpenFileNameW does.
 * Returns 0 or a commdlg error code. */
static DWORD store_result(OPENFILENAMEW *ofn, WCHAR **paths, UINT count)
{
    const WCHAR *name, *ext;
    size_t need, pos, dirlen;
    UINT i;

    if (count == 1)
    {
        need = lstrlenW(paths[0]) + 1;
        if (ofn->Flags & OFN_ALLOWMULTISELECT) need++;      /* double terminated */
        if (need > ofn->nMaxFile)
        {
            if (ofn->nMaxFile >= 2) *(WORD *)ofn->lpstrFile = (WORD)min(need, 0xffff);
            return FNERR_BUFFERTOOSMALL;
        }
        lstrcpyW(ofn->lpstrFile, paths[0]);
        if (ofn->Flags & OFN_ALLOWMULTISELECT) ofn->lpstrFile[need - 1] = 0;
        name = wcsrchr(paths[0], '\\');
        name = name ? name + 1 : paths[0];
        ofn->nFileOffset = (WORD)(name - paths[0]);
        ext = wcsrchr(name, '.');
        ofn->nFileExtension = ext ? (WORD)(ext + 1 - paths[0]) : 0;
        if (ofn->lpstrFileTitle && ofn->nMaxFileTitle) lstrcpynW(ofn->lpstrFileTitle, name, ofn->nMaxFileTitle);
        return 0;
    }

    /* several files: "dir\0name1\0name2\0\0", all from one folder */
    name = wcsrchr(paths[0], '\\');
    dirlen = name ? (size_t)(name - paths[0]) : 0;
    need = dirlen + 1;
    for (i = 0; i < count; i++)
    {
        if (wcsncmp(paths[i], paths[0], dirlen) || paths[i][dirlen] != '\\') return CDERR_GENERALCODES;
        need += lstrlenW(paths[i] + dirlen + 1) + 1;
    }
    need++;
    if (need > ofn->nMaxFile)
    {
        if (ofn->nMaxFile >= 2) *(WORD *)ofn->lpstrFile = (WORD)min(need, 0xffff);
        return FNERR_BUFFERTOOSMALL;
    }
    memcpy(ofn->lpstrFile, paths[0], dirlen * sizeof(WCHAR));
    ofn->lpstrFile[dirlen] = 0;
    pos = dirlen + 1;
    for (i = 0; i < count; i++)
    {
        lstrcpyW(ofn->lpstrFile + pos, paths[i] + dirlen + 1);
        pos += lstrlenW(paths[i] + dirlen + 1) + 1;
    }
    ofn->lpstrFile[pos] = 0;
    ofn->nFileOffset = (WORD)(dirlen + 1);
    ofn->nFileExtension = 0;
    if (ofn->lpstrFileTitle && ofn->nMaxFileTitle) ofn->lpstrFileTitle[0] = 0;
    return 0;
}

/* Returns 1 (file chosen), 0 (cancelled or error, see set_error) or -1 (let Wine do it). */
static int native_dialog(OPENFILENAMEW *ofn, BOOL save)
{
    IFileDialog *dlg = NULL;
    COMDLG_FILTERSPEC *filters = NULL;
    FILEOPENDIALOGOPTIONS opts = 0;
    WCHAR *paths[256];
    UINT nfilters, npaths = 0, index, i;
    HRESULT hr, init;
    int ret = -1;

    init = CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    hr = CoCreateInstance(save ? &CLSID_FileSaveDialog : &CLSID_FileOpenDialog, NULL, CLSCTX_INPROC_SERVER,
                          &IID_IFileDialog, (void **)&dlg);
    trace("%s flags %08lx: CoCreateInstance %08lx", save ? "save" : "open", ofn->Flags, hr);
    if (FAILED(hr)) goto done;

    if ((nfilters = parse_filters(ofn->lpstrFilter, &filters)))
    {
        IFileDialog_SetFileTypes(dlg, nfilters, filters);
        index = ofn->nFilterIndex ? ofn->nFilterIndex : 1;
        IFileDialog_SetFileTypeIndex(dlg, min(index, nfilters));
    }
    if (ofn->lpstrTitle) IFileDialog_SetTitle(dlg, ofn->lpstrTitle);
    if (ofn->lpstrDefExt) IFileDialog_SetDefaultExtension(dlg, ofn->lpstrDefExt);
    set_initial_folder(dlg, ofn);
    if (ofn->lpstrFile[0])
    {
        const WCHAR *name = wcsrchr(ofn->lpstrFile, '\\');
        name = name ? name + 1 : ofn->lpstrFile;
        if (*name && !wcschr(name, '*') && !wcschr(name, '?')) IFileDialog_SetFileName(dlg, name);
    }

    IFileDialog_GetOptions(dlg, &opts);
    opts |= FOS_FORCEFILESYSTEM | FOS_NOCHANGEDIR;
    if (ofn->Flags & OFN_ALLOWMULTISELECT) opts |= FOS_ALLOWMULTISELECT;
    if (ofn->Flags & OFN_FILEMUSTEXIST) opts |= FOS_FILEMUSTEXIST;
    if (ofn->Flags & OFN_PATHMUSTEXIST) opts |= FOS_PATHMUSTEXIST;
    if (ofn->Flags & OFN_OVERWRITEPROMPT) opts |= FOS_OVERWRITEPROMPT;
    if (ofn->Flags & OFN_NOVALIDATE) opts |= FOS_NOVALIDATE;
    IFileDialog_SetOptions(dlg, opts);

    hr = IFileDialog_Show(dlg, ofn->hwndOwner);
    trace("  Show %08lx", hr);
    if (hr == HRESULT_FROM_WIN32(ERROR_CANCELLED))
    {
        ret = 0;
        set_error(0);
        goto done;
    }
    if (FAILED(hr))
    {
        ret = 0;
        set_error(CDERR_GENERALCODES);
        goto done;
    }

    if (!save && (ofn->Flags & OFN_ALLOWMULTISELECT))
    {
        IShellItemArray *items;
        DWORD count = 0;
        if (SUCCEEDED(IFileOpenDialog_GetResults((IFileOpenDialog *)dlg, &items)))
        {
            IShellItemArray_GetCount(items, &count);
            for (i = 0; i < count && npaths < ARRAYSIZE(paths); i++)
            {
                IShellItem *item;
                if (SUCCEEDED(IShellItemArray_GetItemAt(items, i, &item)))
                {
                    if (SUCCEEDED(IShellItem_GetDisplayName(item, SIGDN_FILESYSPATH, &paths[npaths]))) npaths++;
                    IShellItem_Release(item);
                }
            }
            IShellItemArray_Release(items);
        }
    }
    else
    {
        IShellItem *item;
        if (SUCCEEDED(IFileDialog_GetResult(dlg, &item)))
        {
            if (SUCCEEDED(IShellItem_GetDisplayName(item, SIGDN_FILESYSPATH, &paths[0]))) npaths = 1;
            IShellItem_Release(item);
        }
    }
    for (i = 0; i < npaths; i++) trace("  result %ls", paths[i]);

    ret = 0;
    if (!npaths)
    {
        set_error(CDERR_GENERALCODES);
        goto done;
    }
    if (nfilters && SUCCEEDED(IFileDialog_GetFileTypeIndex(dlg, &index))) ofn->nFilterIndex = index;
    {
        DWORD err = store_result(ofn, paths, npaths);
        set_error(err);
        if (!err)
        {
            ret = 1;
            if (!(ofn->Flags & OFN_NOCHANGEDIR))
            {
                WCHAR dir[MAX_PATH];
                lstrcpynW(dir, ofn->lpstrFile, min(ofn->nFileOffset, MAX_PATH));
                SetCurrentDirectoryW(dir);
            }
        }
    }

done:
    for (i = 0; i < npaths; i++) CoTaskMemFree(paths[i]);
    HeapFree(GetProcessHeap(), 0, filters);
    if (dlg) IFileDialog_Release(dlg);
    if (SUCCEEDED(init)) CoUninitialize();
    return ret;
}

static BOOL dialog(OPENFILENAMEW *ofn, BOOL save, void *wine_fn)
{
    int r;

    clear_error();
    if (can_handle(ofn) && (r = native_dialog(ofn, save)) >= 0) return r;
    trace("%s: passed to Wine", save ? "save" : "open");
    clear_error();
    return wine_fn ? ((ofn_fn)wine_fn)(ofn) : FALSE;
}

BOOL WINAPI GetOpenFileNameW(OPENFILENAMEW *ofn)
{
    return dialog(ofn, FALSE, ptr_GetOpenFileNameW);
}

BOOL WINAPI GetSaveFileNameW(OPENFILENAMEW *ofn)
{
    return dialog(ofn, TRUE, ptr_GetSaveFileNameW);
}

DWORD WINAPI CommDlgExtendedError(void)
{
    ULONG_PTR v = tls_index != TLS_OUT_OF_INDEXES ? (ULONG_PTR)TlsGetValue(tls_index) : 0;
    if (v & 0x80000000) return (DWORD)(v & 0x7fffffff);
    return ptr_CommDlgExtendedError ? ((err_fn)ptr_CommDlgExtendedError)() : 0;
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, void *reserved)
{
    if (reason == DLL_PROCESS_ATTACH)
    {
        WCHAR path[MAX_PATH];

        self = inst;
        DisableThreadLibraryCalls(inst);
        tls_index = TlsAlloc();
        GetSystemDirectoryW(path, MAX_PATH - 16);
        lstrcatW(path, L"\\comdlg32.dll");
        if (!(real = LoadLibraryW(path)) || real == inst) return FALSE;
#define FORWARD(name) ptr_##name = (void *)GetProcAddress(real, #name);
#include "forward.h"
#undef FORWARD
        ptr_GetOpenFileNameW = (void *)GetProcAddress(real, "GetOpenFileNameW");
        ptr_GetSaveFileNameW = (void *)GetProcAddress(real, "GetSaveFileNameW");
        ptr_CommDlgExtendedError = (void *)GetProcAddress(real, "CommDlgExtendedError");
        install_msgbox_hooks(inst);
        install_wm_fixes(inst);
    }
    return TRUE;
}

