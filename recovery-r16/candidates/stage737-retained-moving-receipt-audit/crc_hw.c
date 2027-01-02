#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <nmmintrin.h>
/* Independent hardware CRC32C (Castagnoli), not the Python table in CI. */
uint32_t crc32c(const unsigned char *p, size_t n) {
    uint64_t c=0xffffffffu;
    while(n>=8){uint64_t w;memcpy(&w,p,8);c=_mm_crc32_u64(c,w);p+=8;n-=8;}
    while(n--){c=_mm_crc32_u8((uint32_t)c,*p++);}
    return (uint32_t)c ^ 0xffffffffu;
}
