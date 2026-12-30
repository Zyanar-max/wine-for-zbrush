/*
 * winhttp.dll proxy for Maxon App / Maxon service under Wine.
 *
 * Two places where Windows' WinHTTP is more forgiving than Wine's, both hit by
 * the Maxon App and its service ("Red Giant Service.exe"):
 *
 * 1. WinHttpOpenRequest gets lowercase verbs ("get", "post"). Windows sends
 *    them in uppercase; Wine sends them unchanged and Cloudflare in front of
 *    id.maxon.net / packages.maxon.net answers "400 Bad Request".
 *    -> the verb is uppercased.
 *
 * 2. WinHttpSendRequest / WinHttpAddRequestHeaders get header blocks with
 *    empty lines ("\nAuthorization: Bearer ..."). Windows skips them; Wine
 *    fails with ERROR_WINHTTP_INVALID_HEADER and the request is never sent
 *    (after sign-in the profile request fails, so the login never completes).
 *    -> empty lines are removed, lines are joined with CRLF.
 *
 * 3. Maxon.exe only: its page (WebView2) is drawn by another process. Under Wine something can end up on top
 *    of it (white after a long rest, black after the start), and a page where nothing moves never repairs that.
 *    -> the page is asked to draw itself again: twice a second for 5 s after the window appeared, moved, changed
 *       its size or got the focus, then every 2 s. Never while it is minimised.
 *
 * This DLL sits next to those executables (DllOverrides winhttp=n,b for them
 * only) and passes every other call unchanged to Wine's own winhttp.dll.
 *
 * Debug log: set MXWINHTTP_DEBUG=1 -> lines on stderr (Wine log).
 */
#include <windows.h>
#include <winhttp.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

static HMODULE real;
static int debug;

#define FORWARD(name) void *ptr_##name;
#include "forward.h"
#undef FORWARD

typedef HINTERNET (WINAPI *open_request_fn)(HINTERNET, LPCWSTR, LPCWSTR, LPCWSTR,
                                            LPCWSTR, LPCWSTR *, DWORD);
typedef BOOL (WINAPI *send_request_fn)(HINTERNET, LPCWSTR, DWORD, LPVOID, DWORD,
                                       DWORD, DWORD_PTR);
typedef BOOL (WINAPI *add_headers_fn)(HINTERNET, LPCWSTR, DWORD, DWORD);

static open_request_fn real_open_request;
static send_request_fn real_send_request;
static add_headers_fn real_add_headers;

HINTERNET WINAPI WinHttpOpenRequest(HINTERNET connect, LPCWSTR verb, LPCWSTR object,
                                    LPCWSTR version, LPCWSTR referrer,
                                    LPCWSTR *types, DWORD flags)
{
    WCHAR upper[32];
    LPCWSTR use = verb;

    if (verb)
    {
        size_t i, len = lstrlenW(verb);
        BOOL changed = FALSE;

        if (len < ARRAYSIZE(upper))
        {
            for (i = 0; i <= len; i++)
            {
                WCHAR c = verb[i];
                if (c >= L'a' && c <= L'z') { c = c - L'a' + L'A'; changed = TRUE; }
                upper[i] = c;
            }
            if (changed) use = upper;
        }
        if (debug && changed)
            fprintf(stderr, "mxwinhttp: verb %ls -> %ls\n", verb, upper);
    }
    if (!real_open_request)
    {
        SetLastError(ERROR_PROC_NOT_FOUND);
        return NULL;
    }
    return real_open_request(connect, use, object, version, referrer, types, flags);
}

/* Returns a new header block without empty lines (CRLF separated, NUL terminated),
 * or NULL if the block needs no change. *out_len gets its length in WCHARs. */
static WCHAR *clean_headers(LPCWSTR headers, DWORD len, DWORD *out_len)
{
    const WCHAR *p, *end, *line;
    WCHAR *out, *o;
    BOOL changed = FALSE;

    if (!headers) return NULL;
    if (len == (DWORD)-1) len = lstrlenW(headers);
    if (!len) return NULL;

    out = malloc((len * 2 + 3) * sizeof(WCHAR));
    if (!out) return NULL;
    o = out;
    p = headers;
    end = headers + len;
    while (p < end)
    {
        const WCHAR *eol = p;
        size_t n;

        while (eol < end && *eol != L'\r' && *eol != L'\n') eol++;
        line = p;
        n = eol - line;
        if (n)
        {
            if (o != out) { *o++ = L'\r'; *o++ = L'\n'; }
            memcpy(o, line, n * sizeof(WCHAR));
            o += n;
        }
        else changed = TRUE;               /* empty line dropped */

        /* line break: CRLF, LF or lone CR */
        if (eol < end && *eol == L'\r')
        {
            eol++;
            if (eol < end && *eol == L'\n') eol++;
            else changed = TRUE;
        }
        else if (eol < end && *eol == L'\n')
        {
            eol++;
            changed = TRUE;                /* LF without CR */
        }
        p = eol;
    }
    *o = 0;
    if (!changed)
    {
        free(out);
        return NULL;
    }
    *out_len = o - out;
    return out;
}

BOOL WINAPI WinHttpSendRequest(HINTERNET request, LPCWSTR headers, DWORD headers_len,
                               LPVOID optional, DWORD optional_len, DWORD total_len,
                               DWORD_PTR context)
{
    DWORD new_len = 0;
    WCHAR *fixed = NULL;
    BOOL ret;

    if (!real_send_request)
    {
        SetLastError(ERROR_PROC_NOT_FOUND);
        return FALSE;
    }
    /* WinHttpSendRequest may return before the request is done (async); Wine copies
     * the header block during the call, so the temporary buffer can be freed after. */
    if (headers && (fixed = clean_headers(headers, headers_len, &new_len)))
    {
        if (debug) fprintf(stderr, "mxwinhttp: SendRequest headers cleaned (%lu chars)\n",
                           (unsigned long)new_len);
        headers = new_len ? fixed : NULL;
        headers_len = new_len ? new_len : 0;
    }
    ret = real_send_request(request, headers, headers_len, optional, optional_len,
                            total_len, context);
    free(fixed);
    return ret;
}

BOOL WINAPI WinHttpAddRequestHeaders(HINTERNET request, LPCWSTR headers, DWORD len,
                                     DWORD flags)
{
    DWORD new_len = 0;
    WCHAR *fixed = NULL;
    BOOL ret;

    if (!real_add_headers)
    {
        SetLastError(ERROR_PROC_NOT_FOUND);
        return FALSE;
    }
    if (headers && (fixed = clean_headers(headers, len, &new_len)))
    {
        if (debug) fprintf(stderr, "mxwinhttp: AddRequestHeaders cleaned (%lu chars)\n",
                           (unsigned long)new_len);
        if (!new_len)
        {
            free(fixed);
            return TRUE;                   /* nothing left to add */
        }
        headers = fixed;
        len = new_len;
    }
    ret = real_add_headers(request, headers, len, flags);
    free(fixed);
    return ret;
}

static BOOL CALLBACK redraw_page(HWND hwnd, LPARAM lp)
{
    char name[32];
    if (GetClassNameA(hwnd, name, sizeof(name)) && !strncmp(name, "Chrome_", 7) && IsWindowVisible(hwnd))
        RedrawWindow(hwnd, NULL, 0, RDW_INVALIDATE);
    return TRUE;
}

/* lp: NULL = redraw; otherwise add up what the windows look like now, to notice a change */
static BOOL CALLBACK redraw_window(HWND hwnd, LPARAM lp)
{
    DWORD pid, *sum = (DWORD *)lp;
    RECT rc;
    GetWindowThreadProcessId(hwnd, &pid);
    if (pid == GetCurrentProcessId() && IsWindowVisible(hwnd) && !IsIconic(hwnd))
    {
        if (!sum) EnumChildWindows(hwnd, redraw_page, 0);
        else if (GetWindowRect(hwnd, &rc))
            *sum = *sum * 31 + (DWORD)(ULONG_PTR)hwnd + rc.left * 3 + rc.top * 5 + rc.right * 7 + rc.bottom * 11 + (GetForegroundWindow() == hwnd);
    }
    return TRUE;
}

static DWORD WINAPI keep_drawn(void *arg)
{
    DWORD last = 0, now, n = 0;
    for (;;)
    {
        Sleep(500);
        now = 0;
        EnumWindows(redraw_window, (LPARAM)&now);
        n = now == last ? n + 1 : 0;
        last = now;
        if (now && (n < 10 || n % 4 == 0)) EnumWindows(redraw_window, 0);
    }
    return 0;
}

static BOOL is_maxon_app(void)
{
    WCHAR path[MAX_PATH], *name;
    DWORD len = GetModuleFileNameW(NULL, path, MAX_PATH);
    if (!len || len == MAX_PATH) return FALSE;
    name = wcsrchr(path, '\\');
    return !lstrcmpiW(name ? name + 1 : path, L"Maxon.exe");
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, void *reserved)
{
    if (reason == DLL_PROCESS_ATTACH)
    {
        WCHAR path[MAX_PATH];
        char env[8];

        DisableThreadLibraryCalls(inst);
        debug = GetEnvironmentVariableA("MXWINHTTP_DEBUG", env, sizeof(env)) > 0;
        GetSystemDirectoryW(path, MAX_PATH - 16);
        lstrcatW(path, L"\\winhttp.dll");
        if (!(real = LoadLibraryW(path)) || real == inst) return FALSE;
#define FORWARD(name) ptr_##name = (void *)GetProcAddress(real, #name);
#include "forward.h"
#undef FORWARD
        real_open_request = (open_request_fn)GetProcAddress(real, "WinHttpOpenRequest");
        real_send_request = (send_request_fn)GetProcAddress(real, "WinHttpSendRequest");
        real_add_headers = (add_headers_fn)GetProcAddress(real, "WinHttpAddRequestHeaders");
        if (is_maxon_app())
        {
            HANDLE thread = CreateThread(NULL, 0, keep_drawn, NULL, 0, NULL);
            if (thread) CloseHandle(thread);
        }
        if (debug) fprintf(stderr, "mxwinhttp: loaded, real winhttp %p\n", (void *)real);
    }
    return TRUE;
}
