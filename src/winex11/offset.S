# Replaces "call get_win_data" in X11DRV_client_surface_present (winex11.so, soda-11.0-10).
# When the top-level window belongs to another process get_win_data returns NULL and Wine forgets the
# client area offset. Add the window->client offset, or only the menu bar
# height when the window manager draws the frame. Never uses the screen position, so moving is safe.
.text
.globl _start
_start:
    push %rbx
    mov  %rdi,%rbx
    sub  $0xa0,%rsp                 # caller's window is at 0xb8(%rsp), rect_dst at 0xc0(%rsp)
    call get_win_data
    test %rax,%rax
    jne  2f
    cmpq $0,0xb8(%rsp)
    je   1f
    mov  $0x1c,%edx                 # NtUserGetWinMonitorDpi( toplevel, MDT_WINE_RAW_DPI )
    mov  $0x10001,%esi
    mov  %rbx,%rdi
    call NtUserCallHwndParam
    mov  %eax,0x88(%rsp)
    mov  %eax,0x28(%rsp)            # NtUserGetWindowRect( toplevel, &wrect, dpi )
    lea  0x40(%rsp),%rax
    mov  %rax,0x20(%rsp)
    mov  $0x0d,%edx
    lea  0x20(%rsp),%rsi
    mov  %rbx,%rdi
    call NtUserCallHwndParam
    test %eax,%eax
    je   1f
    lea  0x50(%rsp),%rax            # NtUserGetClientRect( toplevel, &crect, dpi )
    mov  %rax,0x20(%rsp)
    mov  $0x0e,%edx
    lea  0x20(%rsp),%rsi
    mov  %rbx,%rdi
    call NtUserCallHwndParam
    test %eax,%eax
    je   1f
    lea  0x7c(%rsp),%rax            # XGetGeometry( gdi_display, window, &root, &x, &y, &w, &h, &bw, &depth )
    mov  %rax,(%rsp)
    lea  0x80(%rsp),%rax
    mov  %rax,8(%rsp)
    lea  0x84(%rsp),%rax
    mov  %rax,0x10(%rsp)
    mov  gdi_display(%rip),%rdi
    mov  0xb8(%rsp),%rsi
    lea  0x68(%rsp),%rdx
    lea  0x70(%rsp),%rcx
    lea  0x74(%rsp),%r8
    lea  0x78(%rsp),%r9
    call XGetGeometry
    test %eax,%eax
    je   1f
    mov  0x48(%rsp),%eax            # X window == whole Windows window: Wine draws the frame itself
    sub  0x40(%rsp),%eax
    cmp  0x78(%rsp),%eax
    jne  3f
    mov  0x4c(%rsp),%eax
    sub  0x44(%rsp),%eax
    cmp  0x7c(%rsp),%eax
    je   4f
3:  mov  0x7c(%rsp),%eax            # the window manager draws the frame: only a menu bar can be above the client area
    sub  0x5c(%rsp),%eax
    jle  1f
    add  %eax,0xc4(%rsp)
    add  %eax,0xcc(%rsp)
    jmp  1f
4:
    movq $0,0x60(%rsp)              # NtUserMapWindowPoints( toplevel, 0, &pt, 1, dpi )
    movq $0,0x20(%rsp)
    lea  0x60(%rsp),%rax
    mov  %rax,0x28(%rsp)
    movl $1,0x30(%rsp)
    mov  0x88(%rsp),%eax
    mov  %eax,0x34(%rsp)
    mov  $0x14,%edx
    lea  0x20(%rsp),%rsi
    mov  %rbx,%rdi
    call NtUserCallHwndParam
    movq 0x60(%rsp),%xmm0           # rect_dst += client origin - window origin
    movq 0x40(%rsp),%xmm1
    psubd %xmm1,%xmm0
    punpcklqdq %xmm0,%xmm0
    movdqu 0xc0(%rsp),%xmm1
    paddd %xmm1,%xmm0
    movdqu %xmm0,0xc0(%rsp)
1:  xor  %eax,%eax
2:  add  $0xa0,%rsp
    pop  %rbx
    ret
