/* Emit the status, count and complete output storage for a few fixed inputs.
 * The Python test derives expectations separately from the v1 contract. */
#include "api.h"
#include <stdio.h>

static void observe(const char *name, const int16_t *data, uint16_t n, uint16_t capacity)
{
    uint16_t indices[129];
    uint16_t count = 999;
    for (unsigned i = 0; i < 129; ++i)
        indices[i] = 999;

    loc_status status = loc_find(data, n, indices, capacity, &count);
    printf("%s %d %u", name, (int)status, (unsigned)count);
    for (unsigned i = 0; i < 129; ++i)
        printf(" %u", (unsigned)indices[i]);
    putchar('\n');
}

int main(void)
{
    const int16_t edge[] = {3};
    const int16_t hits[] = {4, 5};
    const int16_t sparse[] = {-1, 3, 2, 7};
    int16_t full[129];
    for (unsigned i = 0; i < 129; ++i)
        full[i] = 3;

    observe("empty", NULL, 0, 0);
    observe("null", NULL, 1, 1);
    observe("equal", edge, 1, 1);
    observe("short", hits, 2, 1);
    observe("exact", hits, 2, 2);
    observe("order", sparse, 4, 3);
    observe("max_short", full, 128, 127);
    observe("max", full, 128, 128);
    observe("spare", full, 128, 129);
    observe("oversize", full, 129, 129);
    return 0;
}
