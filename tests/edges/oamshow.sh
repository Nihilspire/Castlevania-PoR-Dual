#!/bin/bash
# The visible OAM entries of the last dump in a log (POR_WIDE_OAM=1).
n=$(grep -c '^oam: shift' "$1")
awk -v want="$n" '/^oam: shift/{blk++; if (blk == want) print} /^oam /{ if (blk == want) print }' "$1" | grep -v 'y 192 x    0 '
