# 64-Maze Blitz: Bit-Parallel BFS + Corridor Routing

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Chapo1245/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-chapo124574/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Chapo1245/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-chapo124574/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

<sub>Entered on [make.fun](https://make.fun/?ref=wtacm6ft&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>

Entry for the [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun — exact shortest path (4-directional) for up to 64 grid mazes per batch, fastest total CPU time wins.

## How it works

`main.py` (Python 3.13 stdlib only) reads `/input/<id>.in` and writes answers to `/output/<id>.out` — file I/O, as the bounty requires.

Two engines, picked per maze:

1. **Packed bitset BFS.** One Python int holds a whole maze (bit `r*(C+1)+c`). Column `C` of every row is a guard bit that is never open, so a `<<1`/`>>1` shift can never wrap into the next row and no column masks are needed. One BFS level is 4 shifts + 3 ORs + 2 ANDs, expanding a whole frontier layer of up to 14,400 cells at once — roughly 3x faster than a deque BFS on wide, branching mazes.
2. **Padded deque BFS (corridor fallback).** The packed engine costs O(grid size) per level however small the frontier is, so on a 1-cell-wide corridor with thousands of levels it loses to a plain deque. If the frontier is still tiny (≤ 8 cells) at both level 32 and level 64, the maze is corridor-like and we restart it with the deque (flat `#`-bordered grid, list queue + head index, no bounds checks).

## Local timing (this VM, Python 3.12, wall incl. ~27 ms interpreter start)

| case | this entry | flat-deque baseline |
| --- | --- | --- |
| p1-practice (40 mazes, ~212k cells) | ~40 ms | ~74 ms |
| 19 open 120×120 mazes | ~55 ms | ~151 ms |
| 10 serpentine 117×117 mazes (path 6728) | ~64 ms | ~81 ms |
| 12 braided 120×120 mazes (paths ~2000–2700) | ~53 ms | ~55 ms |
| 64 mixed mazes | ~32 ms | ~47 ms |

All 3 public examples pass byte-identically against `examples/reference/`.

## License

MIT — see [LICENSE](LICENSE).
