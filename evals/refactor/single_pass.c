/* Alternative candidate used for design review exercises. */
#include "api.h"

loc_status loc_find(const int16_t *samples, uint16_t n,
                    uint16_t *indices, uint16_t capacity, uint16_t *count)
{
    if (!count || n > 128 || (!samples && n) || (!indices && capacity))
        return LOC_INVALID;

    uint16_t found = 0;
    for (uint16_t i = 0; i < n; ++i) {
        if (samples[i] > 3) {
            if (found < capacity)
                indices[found] = i;
            ++found;
        }
    }
    *count = found;
    return found > capacity ? LOC_SPACE : LOC_OK;
}
