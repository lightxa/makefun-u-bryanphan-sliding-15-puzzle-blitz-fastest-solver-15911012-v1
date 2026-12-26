# Sliding 15-Puzzle Blitz: Fastest Solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lightxa/makefun-u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-v1/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lightxa/makefun-u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-v1/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact solver for the 4x4 sliding 15-puzzle. It reads boards back to
back (four lines of four integers each, 0 for the blank) and writes
the fewest single-tile slides solving each board, one integer per
line, in input order.

## Method

Tiles split into three disjoint groups of five: (2, 3, 4, 7, 8),
(1, 5, 6, 9, 10) and (11, 12, 13, 14, 15). For each group a pattern
database was built offline with 0-1 BFS over abstract states holding
only the five group tile cells and the blank cell, goal tiles home
with the blank in cell 15. Sliding a group tile costs 1; sliding any
other tile only moves the blank and costs 0. Projecting a real
solution onto one group gives an abstract walk costing exactly that
group's slides, so the table value bounds those slides, and the three
values add because the groups are disjoint.

The transposed board with transposed labels is the same puzzle, so
reading the same tables that way gives a second bound; the heuristic
is the larger of the two. Search is IDA*: depth-first search bounded
by g + h, raising the bound to the smallest exceeded value each
round, immediate reversals aside. The heuristic never overestimates,
so the first solution found is proven optimal; no answer comes from
the bound alone.

## Table storage

Each table is indexed by nibbles: blank cell in the low nibble, then
the five group tile cells in group order, into 2**24 bytes. The
stored byte is the table value minus the group Manhattan distance;
colliding-nibble entries are 0. The three tables concatenated,
LZMA-compressed and base64-encoded as one line of text live in
table.txt, keeping the repository under 1 MiB. The search maintains
all six table indices (three per reading) incrementally.

## Running

With a case file in MAKEFUN_INPUT_DIR (default /input) the program
writes the matching answer in MAKEFUN_OUTPUT_DIR (default /output).
Without one it reads boards from stdin and writes answers to stdout:

    python3 -P -s main.py < sample.txt

Python 3 standard library only.

## Tests

All seven public example files pass byte for byte against their
reference outputs, in stdin mode and in file mode; the solved board
answers 0.

## License

MIT, see LICENSE.
