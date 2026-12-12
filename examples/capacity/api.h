#ifndef SAMPLE_LOCATOR_V1_H
#define SAMPLE_LOCATOR_V1_H

#include <stdint.h>

typedef enum { LOC_OK, LOC_SPACE, LOC_INVALID } loc_status;

/* Borrow samples and output storage for one synchronous call.
 * Write ascending zero-based indices of samples >= 3. At most 128 samples.
 * LOC_SPACE writes only the required count. Retry the unchanged request.
 * LOC_INVALID leaves all outputs unchanged. See README.md for preconditions. */
loc_status loc_find(const int16_t *samples, uint16_t n,
                    uint16_t *indices, uint16_t capacity, uint16_t *count);

#endif
