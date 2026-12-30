# Window class = the program's own name. Called in place of getenv("SteamAppId") in set_initial_wm_hints.
# SteamAppId is set -> as before. Not set -> "maxon.exe", "zbrush.exe" ... so the window becomes steam_app_maxon.exe
# instead of the same "steam_proton" for everything. BUF = unused, zeroed end of the .bss page.
.intel_syntax noprefix
.globl _start
_start:
    push rbx
    call GETENV
    test rax, rax
    jz 1f
    cmp byte ptr [rax], 0
    jne 9f
1:  call NtCurrentTeb
    mov rcx, rax
    xor eax, eax
    test rcx, rcx
    jz 9f
    mov rcx, [rcx+0x60]             # PEB
    test rcx, rcx
    jz 9f
    mov rcx, [rcx+0x20]             # ProcessParameters
    test rcx, rcx
    jz 9f
    movzx edx, word ptr [rcx+0x60]  # ImagePathName.Length, bytes
    mov rsi, [rcx+0x68]             # ImagePathName.Buffer
    test rsi, rsi
    jz 9f
    shr edx, 1
    jz 9f
    lea r8, [rsi+rdx*2]             # end
    mov rdi, r8
2:  cmp rdi, rsi                    # back to the last \ or /
    jbe 3f
    movzx eax, word ptr [rdi-2]
    cmp eax, 0x5c
    je 3f
    cmp eax, 0x2f
    je 3f
    sub rdi, 2
    jmp 2b
3:  xor eax, eax
    cmp rdi, r8
    jae 9f
    lea rbx, [rip+BUF]
    xor ecx, ecx
4:  cmp rdi, r8
    jae 6f
    cmp ecx, 60
    jae 6f
    movzx eax, word ptr [rdi]
    add rdi, 2
    lea edx, [rax-0x41]
    cmp edx, 25
    ja 5f
    add eax, 32                     # lower case
5:  cmp eax, 0x20
    jbe 7f
    cmp eax, 0x7f
    jb 8f
7:  mov eax, 0x5f                   # anything unusual -> _
8:  mov [rbx+rcx], al
    inc ecx
    jmp 4b
6:  mov byte ptr [rbx+rcx], 0
    mov rax, rbx
9:  pop rbx
    ret
