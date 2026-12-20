/* jump thunks for the forwarded exports (generated) */
    .text
    .globl fwd_ChooseColorA
fwd_ChooseColorA:
    jmp *ptr_ChooseColorA(%rip)
    .globl fwd_ChooseColorW
fwd_ChooseColorW:
    jmp *ptr_ChooseColorW(%rip)
    .globl fwd_ChooseFontA
fwd_ChooseFontA:
    jmp *ptr_ChooseFontA(%rip)
    .globl fwd_ChooseFontW
fwd_ChooseFontW:
    jmp *ptr_ChooseFontW(%rip)
    .globl fwd_DllGetClassObject
fwd_DllGetClassObject:
    jmp *ptr_DllGetClassObject(%rip)
    .globl fwd_DllRegisterServer
fwd_DllRegisterServer:
    jmp *ptr_DllRegisterServer(%rip)
    .globl fwd_DllUnregisterServer
fwd_DllUnregisterServer:
    jmp *ptr_DllUnregisterServer(%rip)
    .globl fwd_FindTextA
fwd_FindTextA:
    jmp *ptr_FindTextA(%rip)
    .globl fwd_FindTextW
fwd_FindTextW:
    jmp *ptr_FindTextW(%rip)
    .globl fwd_GetFileTitleA
fwd_GetFileTitleA:
    jmp *ptr_GetFileTitleA(%rip)
    .globl fwd_GetFileTitleW
fwd_GetFileTitleW:
    jmp *ptr_GetFileTitleW(%rip)
    .globl fwd_GetOpenFileNameA
fwd_GetOpenFileNameA:
    jmp *ptr_GetOpenFileNameA(%rip)
    .globl fwd_GetSaveFileNameA
fwd_GetSaveFileNameA:
    jmp *ptr_GetSaveFileNameA(%rip)
    .globl fwd_LoadAlterBitmap
fwd_LoadAlterBitmap:
    jmp *ptr_LoadAlterBitmap(%rip)
    .globl fwd_PageSetupDlgA
fwd_PageSetupDlgA:
    jmp *ptr_PageSetupDlgA(%rip)
    .globl fwd_PageSetupDlgW
fwd_PageSetupDlgW:
    jmp *ptr_PageSetupDlgW(%rip)
    .globl fwd_PrintDlgA
fwd_PrintDlgA:
    jmp *ptr_PrintDlgA(%rip)
    .globl fwd_PrintDlgExA
fwd_PrintDlgExA:
    jmp *ptr_PrintDlgExA(%rip)
    .globl fwd_PrintDlgExW
fwd_PrintDlgExW:
    jmp *ptr_PrintDlgExW(%rip)
    .globl fwd_PrintDlgW
fwd_PrintDlgW:
    jmp *ptr_PrintDlgW(%rip)
    .globl fwd_ReplaceTextA
fwd_ReplaceTextA:
    jmp *ptr_ReplaceTextA(%rip)
    .globl fwd_ReplaceTextW
fwd_ReplaceTextW:
    jmp *ptr_ReplaceTextW(%rip)
    .globl fwd_WantArrows
fwd_WantArrows:
    jmp *ptr_WantArrows(%rip)
    .globl fwd_dwLBSubclass
fwd_dwLBSubclass:
    jmp *ptr_dwLBSubclass(%rip)
    .globl fwd_dwOKSubclass
fwd_dwOKSubclass:
    jmp *ptr_dwOKSubclass(%rip)
