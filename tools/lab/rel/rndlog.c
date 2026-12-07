#define _GNU_SOURCE
#include <stdio.h>
#include <stdarg.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <dlfcn.h>
ssize_t getrandom(void *b, size_t n, unsigned f){ fprintf(stderr,"RND getrandom %u\n",(unsigned)n); return syscall(SYS_getrandom,b,n,f);}
long syscall(long nr, ...){ va_list a; va_start(a,nr); long x1=va_arg(a,long),x2=va_arg(a,long),x3=va_arg(a,long),x4=va_arg(a,long),x5=va_arg(a,long); va_end(a);
 if(nr==SYS_getrandom) fprintf(stderr,"RND syscall getrandom %ld\n",x2);
 static long(*real)(long,...); if(!real) real=dlsym(RTLD_NEXT,"syscall"); return real(nr,x1,x2,x3,x4,x5);}
