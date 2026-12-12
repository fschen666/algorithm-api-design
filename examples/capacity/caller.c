#include "api.h"

/* Minimal application call site. A nonzero return reports a failed check.
 * The array lives through both calls. Only the advertised capacity changes. */
int check_retry(void)
{
    const int16_t samples[] = {2, 3, 7};
    uint16_t indices[2] = {99, 99};
    uint16_t count = 0;

    loc_status rc = loc_find(samples, 3, indices, 1, &count);
    if (rc != LOC_SPACE || count != 2 || indices[0] != 99 || indices[1] != 99)
        return 1;

    rc = loc_find(samples, 3, indices, 2, &count);
    if (rc != LOC_OK || count != 2 || indices[0] != 1 || indices[1] != 2)
        return 2;
    return 0;
}
