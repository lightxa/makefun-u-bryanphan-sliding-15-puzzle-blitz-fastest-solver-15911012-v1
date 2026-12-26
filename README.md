# Sliding 15-Puzzle Blitz: Fastest Solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lightxa/makefun-u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-v1/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lightxa/makefun-u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-v1/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact solver for the 4x4 sliding 15-puzzle. It reads a file of boards
(four lines of four integers per board, 0 for the blank, boards back to
back) and writes the fewest number of single-tile slides that solves
each board, one integer per line, in input order.

## Method

The tiles are split into three disjoint groups of five:
(2, 3, 4, 7, 8), (1, 5, 6, 9, 10) and (11, 12, 13, 14, 15).
The group split was chosen by local search over tile swaps, scoring
each split by the mean heuristic value on practice boards plus random
solvable boards.

For each group, a pattern database was built offline. An abstract
state keeps only the cells of the five group tiles and of the blank.
Sliding a group tile costs 1; sliding any other tile costs 0 and only
moves the blank. The table entry is the exact abstract distance to
the state where the group tiles are home and the blank is in the last
cell, computed with a 0-1 BFS from that goal state. Projecting any
real solution onto one group gives an abstract walk whose cost is
exactly the number of slides of that group's tiles, so a table value
never exceeds that number, and because the groups are disjoint the
sum of the three values is a lower bound on the slides still needed.
This is the additive (disjoint) pattern database method.

The board transposed across the main diagonal, with tile labels
transposed as well, is the same puzzle with the same goal, so reading
the same three tables for the transposed board gives a second lower
bound. The heuristic is the larger of the two bounds. On the practice
boards it sits on average about 6.8 moves below the true answer,
against about 12.6 for Manhattan distance alone.

Search is IDA*: depth-first search bounded by g + h, raising the
bound to the smallest exceeded value after each round, until the goal
is reached. The heuristic never overestimates and each round explores
every path whose bound fits (immediate reversals aside, which no
shortest solution contains), so the first solution found is proven to
use the fewest slides. No answer is printed from the bound alone.

## Table storage

Each table is indexed directly by nibbles. For group tiles
(t0, t1, t2, t3, t4) on cells (p0, p1, p2, p3, p4) with blank cell b,
the index is p4<<20 | p3<<16 | p2<<12 | p1<<8 | p0<<4 | b, into a
bytes object of length 2**24. The stored byte is the table value
minus the Manhattan distance of the five group tiles; unreachable
entries (colliding nibbles) are stored as 0. The three tables are
concatenated, compressed with LZMA and embedded in main.py as base64
text, so the whole repository stays under the 1 MiB limit. The search
maintains the three table indices per reading incrementally, so each
generated board costs six table lookups.

## Running

With a case file in /input, the program writes the matching answer
file in /output:

    python3 -P -s main.py

Without /input it reads boards from standard input and writes answers
to standard output, for local checks:

    python3 -P -s main.py < sample.txt

Python 3.13, standard library only.

## Test results

All seven public example files from the bounty kit pass byte for byte
against their reference outputs. Local timings below are wall time per
whole run in stdin mode on Python 3.12, including table unpacking,
three runs each; the grader runs Python 3.13 in file mode.

| file | result | local wall time |
| --- | --- | --- |
| ex1-brief | pass | 0.38 to 0.46 s |
| ex2-near | pass | 0.30 to 0.33 s |
| p1-practice | pass | 0.45 to 0.47 s |
| p2-practice | pass | 0.43 to 0.53 s |
| p3-practice | pass | 0.46 to 0.47 s |
| p4-practice | pass | 0.47 to 0.50 s |
| p5-longest | pass | 0.63 to 0.69 s |

Extra checks: 200 boards sampled from a breadth-first search out to
16 moves from the solved board all match the BFS distance exactly,
and 100 random scramble walks of 20 to 80 moves all return answers no
larger than the walk length with matching parity.

## License

MIT, see LICENSE.
