# Replaces "call NtUserCallHwndParam" (ExposeWindowSurface) in X11DRV_Expose (winex11.so, soda-11.0-10).
# Wine answers an X Expose by putting its own copy of the window back on the screen. That copy has nothing
# (white) where a child window belongs to another process, like WebView2, and that process is never told.
# So after it, invalidate every child window: whoever draws there draws again.
.text
.globl _start
_start:
    push %rbx
    push %rbp
    push %r12
    mov  %rdi,%rbx
    sub  $0x220,%rsp                # 0x18: count, 0x20: HWND[64]; the stack stays 16-byte aligned
    call NtUserCallHwndParam        # what was here before
    mov  %rax,%r12
    movl $0,0x18(%rsp)
    xor  %edi,%edi                  # NtUserBuildHwndList( 0, hwnd, TRUE, FALSE, 0, 64, list, &count )
    mov  %rbx,%rsi
    mov  $1,%edx
    xor  %ecx,%ecx
    xor  %r8d,%r8d
    mov  $64,%r9d
    lea  0x20(%rsp),%rax
    mov  %rax,(%rsp)
    lea  0x18(%rsp),%rax
    mov  %rax,8(%rsp)
    call NtUserBuildHwndList
    test %eax,%eax
    jne  2f                         # none, or more than 64: not a window like that
    mov  0x18(%rsp),%ebp
    cmp  $64,%ebp
    ja   2f
1:  sub  $1,%ebp
    js   2f
    mov  0x20(%rsp,%rbp,8),%rdi
    cmp  $1,%rdi                    # HWND_BOTTOM ends the list
    jbe  1b
    xor  %esi,%esi                  # NtUserRedrawWindow( child, NULL, 0, RDW_INVALIDATE )
    xor  %edx,%edx
    mov  $1,%ecx
    call NtUserRedrawWindow
    jmp  1b
2:  mov  %r12,%rax
    add  $0x220,%rsp
    pop  %r12
    pop  %rbp
    pop  %rbx
    ret
