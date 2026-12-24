/* "Install Wine for ZBrush": starts setup.py from the folder this file is in.
 *
 * File managers open scripts as text on a double click, but they start real programs. That is the
 * only reason this exists. No libc, so it runs on any x86_64 Linux. Build: see build.sh here. */
#define SYS_write 1
#define SYS_execve 59
#define SYS_exit 60
#define SYS_readlink 89

static long sys3(long n, long a, long b, long c)
{
    long r;
    __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c) : "rcx", "r11", "memory");
    return r;
}

__attribute__((used, noreturn)) void start_c(long *sp)
{
    static char path[4096 + 16];
    static const char script[] = "setup.py", err[] = "Could not start python3\n";
    char **envp = (char **)(sp + 1 + sp[0] + 1);
    long n = sys3(SYS_readlink, (long)"/proc/self/exe", (long)path, 4096);

    if (n > 0 && n < 4096) {
        while (n > 0 && path[n - 1] != '/')
            n--;
        for (unsigned i = 0; i < sizeof script; i++)
            path[n + i] = script[i];
        char *direct[] = { "python3", path, 0 };
        char *by_env[] = { "env", "python3", path, 0 };
        sys3(SYS_execve, (long)"/usr/bin/python3", (long)direct, (long)envp);
        sys3(SYS_execve, (long)"/usr/bin/env", (long)by_env, (long)envp);
    }
    sys3(SYS_write, 2, (long)err, sizeof err - 1);
    sys3(SYS_exit, 1, 0, 0);
    __builtin_unreachable();
}

__asm__(".globl _start\n_start:\n xor %ebp,%ebp\n mov %rsp,%rdi\n and $-16,%rsp\n call start_c\n");
