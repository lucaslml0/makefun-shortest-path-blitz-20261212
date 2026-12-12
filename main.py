"""Shortest paths for many queries on one directed graph.

Reads the single case file in the input directory (MAKEFUN_INPUT_DIR,
falling back to /input) and writes answers to the output directory
(MAKEFUN_OUTPUT_DIR, falling back to /output).  Standard input and
output are not used.

Method
------
Queries are grouped by source, so each distinct source costs one
Dijkstra search no matter how many queries ask from it, repeated pairs
are answered from the same search, and s == t is answered 0 directly.
Each search stops as soon as every target asked from its source has
been settled, instead of exploring the source's whole reach.

Two search variants share that skeleton, chosen by the edge weights:

* General weights: Dijkstra with a binary heap whose entries pack
  (distance, node) into one integer, distance in the high bits.  A
  single-int heap compares and sifts faster than a heap of tuples.
* All weights at most 64: distances then collide heavily, so nodes
  are kept in buckets keyed by distance (a dict of lists) and the
  heap holds only the distinct bucket distances, not every node.

Weights are exact Python integers throughout, so answers past 2**53
stay exact.  Self-loops are dropped while building the adjacency
(non-negative weights mean they can never shorten a path).  The
distance and target arrays are allocated once; only the entries a
search touched are reset afterwards, so a case with hundreds of
sources over small graphs pays no O(N) setup per source.
"""

import os
from heapq import heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    entries = os.listdir(in_dir)
    name = next((x for x in entries if x.endswith(".in")), entries[0])
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    q = nums[2]
    base = 3 + 3 * m  # first query number in nums

    # Group queries by source: source -> {target: [answer indices]}.
    answers = [-1] * q
    by_source = {}
    for i, (s, t) in enumerate(zip(nums[base::2], nums[base + 1::2])):
        if s == t:
            answers[i] = 0
        else:
            targets = by_source.get(s)
            if targets is None:
                by_source[s] = {t: [i]}
            else:
                lst = targets.get(t)
                if lst is None:
                    targets[t] = [i]
                else:
                    lst.append(i)

    if by_source and m:
        adj = [[] for _ in range(n)]
        for j in range(3, base, 3):
            u = nums[j]
            v = nums[j + 1]
            if u != v:
                adj[u].append((v, nums[j + 2]))

        # Bucket search pays off only when weights are tiny; the slice
        # scan short-circuits on the first heavy edge.
        use_buckets = not any(w > 64 for w in nums[5:base:3])

        dist = [None] * n
        is_target = bytearray(n)
        shift = max(1, (n - 1).bit_length())
        mask = (1 << shift) - 1

        for s, targets in by_source.items():
            for t in targets:
                is_target[t] = 1
            remaining = len(targets)
            touched = [s]
            dist[s] = 0

            if use_buckets:
                buckets = {0: [s]}
                bucket_heap = [0]
                push = heappush
                pop = heappop
                done = False
                while bucket_heap and not done:
                    d = pop(bucket_heap)
                    lst = buckets.pop(d, None)
                    if lst is None:
                        continue
                    while lst:
                        u = lst.pop()
                        if d != dist[u]:
                            continue
                        if is_target[u]:
                            remaining -= 1
                            if remaining == 0:
                                done = True
                                break
                        for v, w in adj[u]:
                            nd = d + w
                            dv = dist[v]
                            if dv is None or nd < dv:
                                if dv is None:
                                    touched.append(v)
                                dist[v] = nd
                                bucket = buckets.get(nd)
                                if bucket is None:
                                    buckets[nd] = [v]
                                    push(bucket_heap, nd)
                                else:
                                    bucket.append(v)
            else:
                heap = [s]  # packed (0, s)
                push = heappush
                pop = heappop
                while heap:
                    key = pop(heap)
                    u = key & mask
                    d = key >> shift
                    if d != dist[u]:
                        continue
                    if is_target[u]:
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        dv = dist[v]
                        if dv is None or nd < dv:
                            if dv is None:
                                touched.append(v)
                            dist[v] = nd
                            push(heap, (nd << shift) | v)

            for t, indices in targets.items():
                is_target[t] = 0
                dt = dist[t]
                if dt is not None:
                    for i in indices:
                        answers[i] = dt
            for v in touched:
                dist[v] = None

    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write("\n".join(map(str, answers)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
