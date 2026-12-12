/* Frozen toy implementation for the regression suite. */
#include "api.h"
#include <stddef.h>

loc_status loc_find(const int16_t *samples, uint16_t n,
                    uint16_t *indices, uint16_t capacity, uint16_t *count)
{
    if (!count || n > 128 || (!samples && n) || (!indices && capacity))
        return LOC_INVALID;

    uint16_t pending[128];
    uint16_t found = 0;
    for (uint16_t i = 0; i < n; ++i)
        if (samples[i] >= 3)
            pending[found++] = i;

    *count = found;
    if (capacity < found)
        return LOC_SPACE;
    for (uint16_t i = 0; i < found; ++i)
        indices[i] = pending[i];
    return LOC_OK;
}
