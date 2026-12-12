/* Test fixture with a private count pass followed by a write pass. */
#include "api.h"
#include <stddef.h>

static uint16_t scan(const int16_t *samples, uint16_t n, uint16_t *out)
{
    uint16_t found = 0;
    for (uint16_t i = 0; i < n; ++i) {
        if (samples[i] < 3)
            continue;
        if (out)
            out[found] = i;
        ++found;
    }
    return found;
}

loc_status loc_find(const int16_t *samples, uint16_t n,
                    uint16_t *indices, uint16_t capacity, uint16_t *count)
{
    if (!count || n > 128 || (!samples && n) || (!indices && capacity))
        return LOC_INVALID;

    *count = scan(samples, n, NULL);
    if (*count > capacity)
        return LOC_SPACE;
    scan(samples, n, indices);
    return LOC_OK;
}
