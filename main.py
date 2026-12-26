import base64
import lzma
import os
import sys

# Three disjoint groups of five tiles.  For each group a pattern
# database (kept in table.txt) stores, for every placement of the
# five group tiles plus the blank, how far the exact abstract
# distance sits above the Manhattan distance of those five tiles.
# The abstract distance counts only slides of group tiles; sliding
# any other tile merely moves the blank and costs nothing.  Every
# real solution projects onto such an abstract walk per group, so
# each table value plus its group Manhattan distance is a lower
# bound on the slides of that group's tiles, and the three bounds
# add because the groups share no tile.
GROUPS = ((2, 3, 4, 7, 8), (1, 5, 6, 9, 10), (11, 12, 13, 14, 15))
OFF = 1 << 24

NEIGHBORS = []
for _c in range(16):
    _r, _col = divmod(_c, 4)
    _ns = []
    if _r > 0:
        _ns.append(_c - 4)
    if _r < 3:
        _ns.append(_c + 4)
    if _col > 0:
        _ns.append(_c - 1)
    if _col < 3:
        _ns.append(_c + 1)
    NEIGHBORS.append(tuple(_ns))
NEIGHBORS = tuple(NEIGHBORS)

# Cell index of the transposed board, and Manhattan distance of
# every tile from every cell to its home cell.
TRANSPOSE = tuple((c % 4) * 4 + c // 4 for c in range(16))
MD = [[0] * 16]
for _t in range(1, 16):
    _hr, _hc = divmod(_t - 1, 4)
    MD.append([abs(c // 4 - _hr) + abs(c % 4 - _hc) for c in range(16)])

# SLOT_A[t] is (group, bit shift) of tile t in its table index.
# Reading the transposed board with transposed labels is the same
# puzzle, so tile t takes the slot of its transposed label there.
SLOT_A = [None] * 16
for _g, _tiles in enumerate(GROUPS):
    for _i, _t in enumerate(_tiles):
        SLOT_A[_t] = (_g, 4 + 4 * _i)
SLOT_B = [None] * 16
for _t in range(1, 16):
    SLOT_B[_t] = SLOT_A[TRANSPOSE[_t - 1] + 1]

# Per tile move data for the search inner loop: group, clear mask
# and shift in each reading, plus the Manhattan change of the tile
# for every (blank cell, tile cell) pair packed as blank*16+cell.
MOVE = [None] * 16
for _t in range(1, 16):
    _g1, _sh1 = SLOT_A[_t]
    _g2, _sh2 = SLOT_B[_t]
    _delta = tuple(MD[_t][_b] - MD[_t][_c] for _b in range(16) for _c in range(16))
    MOVE[_t] = (_g1, ~(15 << _sh1), _sh1, _g2, ~(15 << _sh2), _sh2, _delta)
MOVES = tuple(tuple((nb, TRANSPOSE[nb]) for nb in NEIGHBORS[c]) for c in range(16))


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "table.txt"), "rb") as f:
        packed = f.read().strip()
    return lzma.decompress(base64.b64decode(packed))


_ALL = load_tables()
TABLE0 = _ALL[:OFF]
TABLE1 = _ALL[OFF:2 * OFF]
TABLE2 = _ALL[2 * OFF:]
del _ALL


def heuristic(manh, idx):
    a = TABLE0[idx[0]] + TABLE1[idx[1]] + TABLE2[idx[2]]
    b = TABLE0[idx[3]] + TABLE1[idx[4]] + TABLE2[idx[5]]
    return manh + (a if a >= b else b)


def solve(board):
    blank = board.index(0)
    pos = [0] * 16
    manh = 0
    for cell, t in enumerate(board):
        pos[t] = cell
        manh += MD[t][cell]
    idx = [0] * 6
    for g in range(3):
        idx[g] = blank
        idx[3 + g] = TRANSPOSE[blank]
    for t in range(1, 16):
        g, sh = SLOT_A[t]
        idx[g] |= pos[t] << sh
        g, sh = SLOT_B[t]
        idx[3 + g] |= TRANSPOSE[pos[t]] << sh

    bound = heuristic(manh, idx)
    answer = -1
    t0 = TABLE0
    t1 = TABLE1
    t2 = TABLE2
    moves = MOVES
    move = MOVE
    transp = TRANSPOSE

    def dfs(blank, prev, g, manh, i0, i1, i2, i3, i4, i5):
        nonlocal answer
        if manh == 0:
            answer = g
            return -1
        best = 10 ** 9
        tx = transp[blank]
        cands = []
        for nb, ty in moves[blank]:
            if nb == prev:
                continue
            t = board[nb]
            j0 = (i0 & ~15) | nb
            j1 = (i1 & ~15) | nb
            j2 = (i2 & ~15) | nb
            j3 = (i3 & ~15) | ty
            j4 = (i4 & ~15) | ty
            j5 = (i5 & ~15) | ty
            g1, mask1, sh1, g2, mask2, sh2, delta = move[t]
            if g1 == 0:
                j0 = (j0 & mask1) | (blank << sh1)
            elif g1 == 1:
                j1 = (j1 & mask1) | (blank << sh1)
            else:
                j2 = (j2 & mask1) | (blank << sh1)
            if g2 == 0:
                j3 = (j3 & mask2) | (tx << sh2)
            elif g2 == 1:
                j4 = (j4 & mask2) | (tx << sh2)
            else:
                j5 = (j5 & mask2) | (tx << sh2)
            nmanh = manh + delta[(blank << 4) | nb]
            a = t0[j0] + t1[j1] + t2[j2]
            b = t0[j3] + t1[j4] + t2[j5]
            ch = nmanh + (a if a >= b else b)
            if g + 1 + ch > bound:
                if g + 1 + ch < best:
                    best = g + 1 + ch
            else:
                cands.append((ch, nb, t, nmanh, j0, j1, j2, j3, j4, j5))
        cands.sort()
        for ch, nb, t, nmanh, j0, j1, j2, j3, j4, j5 in cands:
            board[blank] = t
            board[nb] = 0
            r = dfs(nb, blank, g + 1, nmanh, j0, j1, j2, j3, j4, j5)
            board[nb] = t
            board[blank] = 0
            if r == -1:
                return -1
            if r < best:
                best = r
        return best

    while True:
        r = dfs(blank, -1, 0, manh, idx[0], idx[1], idx[2], idx[3], idx[4], idx[5])
        if r == -1:
            return answer
        bound = r


def solve_text(data):
    nums = list(map(int, data.split()))
    out = []
    for i in range(0, len(nums) - 15, 16):
        out.append(str(solve(nums[i:i + 16])))
    return "".join(s + "\n" for s in out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as f:
                result = solve_text(f.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write(solve_text(data))


if __name__ == "__main__":
    main()
