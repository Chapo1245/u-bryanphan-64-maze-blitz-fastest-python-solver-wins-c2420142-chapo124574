"""64-Maze Blitz: fastest Python solver. Bit-parallel BFS + corridor routing.

Reads one batch of mazes from /input/<id>.in and writes one shortest-path
length per maze to /output/<id>.out (file I/O; stdin/stdout are unused).

Two engines, picked per maze:

1. Packed bitset BFS. One Python int holds a whole maze (bit r*(C+1)+c).
   Column C of every row is a guard bit that is never open, so a <<1/>>1
   shift can never wrap into the next row and no column masks are needed.
   One BFS level is 4 shifts + 3 ORs + 2 ANDs, expanding a whole frontier
   layer of up to 14,400 cells at once -- roughly 3x faster than a deque
   BFS on wide, branching mazes.

2. Padded deque BFS (fallback for corridors). The packed engine costs
   O(grid size) per level however small the frontier is, so on a 1-cell
   wide corridor with thousands of levels it loses to a plain deque.
   The switch rule: if the frontier is still tiny (<= 8 cells) at BOTH
   level 32 and level 64, the maze is corridor-like and we restart it
   with the deque. Wide mazes grow a big frontier by level 32 and never
   switch. The deque runs on a #-bordered flat grid, so neighbour checks
   need no bounds tests.

Python 3.13 standard library only. No network, no threads, deterministic.
"""
import os
import sys

_TR = bytes.maketrans(b"#.SE", b"0111")


def bfs_deque(rows, r, c, sr, sc, er, ec):
    """Padded flat-grid BFS. The grid is bordered with '#', so neighbour
    checks need no bounds tests. Queue is a list + head index."""
    w = c + 2
    grid = bytearray(b"#" * w)
    for row in rows:
        grid += b"#" + row + b"#"
    grid += b"#" * w
    grid = bytes(grid)
    s = (sr + 1) * w + (sc + 1)
    e = (er + 1) * w + (ec + 1)
    seen = bytearray(len(grid))
    seen[s] = 1
    q = [s]
    head = 0
    d = 0
    while head < len(q):
        end = len(q)
        while head < end:
            u = q[head]
            head += 1
            if u == e:
                return d
            v = u - 1
            if not seen[v] and grid[v] != 35:
                seen[v] = 1
                q.append(v)
            v = u + 1
            if not seen[v] and grid[v] != 35:
                seen[v] = 1
                q.append(v)
            v = u - w
            if not seen[v] and grid[v] != 35:
                seen[v] = 1
                q.append(v)
            v = u + w
            if not seen[v] and grid[v] != 35:
                seen[v] = 1
                q.append(v)
        d += 1
    return -1


def solve_maze(rows, r, c):
    w = c + 1
    open_mask = 0
    sr = sc = er = ec = -1
    for ri, row in enumerate(rows):
        # Row bytes -> C-bit int, LSB = column 0 (row reversed first).
        # translate() is C-speed: '#' -> '0', '.', 'S', 'E' -> '1'.
        open_mask |= int(row[::-1].translate(_TR), 2) << (ri * w)
        j = row.find(b"S")
        if j >= 0:
            sr, sc = ri, j
        j = row.find(b"E")
        if j >= 0:
            er, ec = ri, j
    ebit = 1 << (er * w + ec)
    f = 1 << (sr * w + sc)
    vis = f
    d = 0
    small = False
    while f:
        d += 1
        if d == 32:
            small = f.bit_count() <= 8
        elif d == 64 and small and f.bit_count() <= 8:
            # Corridor-like maze: the packed engine would pay a whole
            # grid-sized bigint op per single-cell level. Restart with
            # the deque, which walks a corridor cell by cell.
            return bfs_deque(rows, r, c, sr, sc, er, ec)
        nf = (((f << 1) | (f >> 1) | (f << w) | (f >> w))
              & open_mask & ~vis)
        if nf & ebit:
            return d
        vis |= nf
        f = nf
    return -1


def solve(data):
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[idx].split())
        idx += 1
        rows = lines[idx:idx + r]
        idx += r
        out.append(str(solve_maze(rows, r, c)))
    return ("\n".join(out) + "\n").encode()


def main():
    # The server mounts the case at /input and /output. The kit's process
    # driver (grade-local --driver process) instead hands the same mounts
    # over as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR, so honour those
    # when set; explicit argv dirs (local testing) win over both.
    in_dir = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
        "MAKEFUN_INPUT_DIR", "/input")
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.environ.get(
        "MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    res = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(res)


if __name__ == "__main__":
    main()
