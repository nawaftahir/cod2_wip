/* timepin.so: LD_PRELOAD shim that pins CLOCK_REALTIME to TIMEPIN (unix seconds) for the release link.
 * Covers the 32-bit and 64-bit time entry points glibc 2.34+ uses on i386. Build: gcc -m32 -shared -fPIC -O2 */
#define _GNU_SOURCE
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <sys/time.h>
#include <sys/syscall.h>
#include <unistd.h>

struct ts64 { int64_t sec; int32_t nsec; int32_t pad; };

static long long pin(void)
{
	const char *s = getenv("TIMEPIN");
	long long v = 0;
	if (!s) return -1;
	while (*s >= '0' && *s <= '9') v = v * 10 + (*s++ - '0');
	return v;
}

int __clock_gettime64(clockid_t id, struct ts64 *t)
{
	long long p = pin();
	if ((id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE) && p >= 0) { t->sec = p; t->nsec = 0; return 0; }
	return syscall(403 /* clock_gettime64 */, id, t);
}

int clock_gettime(clockid_t id, struct timespec *t)
{
	long long p = pin();
	if ((id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE) && p >= 0) { t->tv_sec = p; t->tv_nsec = 0; return 0; }
	return syscall(SYS_clock_gettime, id, t);
}

int __gettimeofday64(struct ts64 *t, void *tz) { long long p = pin(); t->sec = p; t->nsec = 0; return 0; }
int gettimeofday(struct timeval *t, void *tz) { long long p = pin(); t->tv_sec = p; t->tv_usec = 0; return 0; }
time_t time(time_t *t) { time_t p = (time_t)pin(); if (t) *t = p; return p; }
int64_t __time64(int64_t *t) { int64_t p = pin(); if (t) *t = p; return p; }
