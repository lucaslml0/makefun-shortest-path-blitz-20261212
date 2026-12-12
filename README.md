# makefun-shortest-path-blitz-20261212

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/lucaslml0/makefun-shortest-path-blitz-20261212/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/lucaslml0/makefun-shortest-path-blitz-20261212/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fast exact shortest-path answers for up to 50,000 queries on one directed
graph (up to 25,000 nodes / 60,000 edges, weights 0 to 10^12), in a single
stdlib-only Python file. Queries are grouped by source, so each distinct
source costs one Dijkstra search however many queries ask from it; repeated
pairs share that search, `s == t` is answered 0 directly, and each search
stops as soon as every target asked from its source is settled instead of
exploring the whole reach. For general weights the binary heap holds
`(distance, node)` packed into one integer, which sifts faster than tuples;
when every weight is at most 64, distances collide heavily, so nodes sit in
buckets keyed by distance and the heap holds only the distinct bucket
distances. Weights stay exact Python integers throughout, so answers past
2^53 are exact, and unreachable targets answer -1. The distance/target
arrays are allocated once and only touched entries are reset, so hundreds of
sources over small graphs pay no O(N) setup each.

## Run it
```sh
mkdir -p in out
cp your-case.in in/
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
cat out/your-case.out
```
With no environment variables set it reads the only file in `/input` and
writes the matching `.out` file to `/output`, as the grader mounts them.
Input: first line `N M Q`, then `M` lines `u v w` (directed edges), then
`Q` lines `s t` (queries). Output: `Q` lines, the least total weight from
`s` to `t`, or `-1` if unreachable.

---
<sub>Entered on [make.fun](https://make.fun/?ref=w8dfntsk&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
