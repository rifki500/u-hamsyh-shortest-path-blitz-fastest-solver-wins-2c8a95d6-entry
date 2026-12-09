# Shortest Path Blitz — single-source shortest path solver.
#
# Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
# Exact integer arithmetic only (no floats: answers can exceed 2**53).
# Stdlib only, Python 3.13, deterministic.
#
# Speed strategy:
#   * one fast bulk parse (bytes.split + map(int, ...))
#   * flat CSR adjacency (two parallel int lists + offsets) so the
#     relaxation loop indexes plain lists instead of building tuples
#   * queries grouped by source; one Dijkstra per distinct source,
#     early-stopped as soon as that source's last asked target settles
#   * versioned distance array: no O(N) reset per source (matters when
#     a case has hundreds of distinct sources)
#   * duplicate (s, t) pairs answered once
#   * s == t answered 0 without any search

#   * two shortest-path engines: binary-heap Dijkstra in general, and a
#     Dial bucket queue (buckets keyed by exact distance, a heap of live
#     bucket keys) when every weight is small (max <= 64): with few
#     distinct distances the bucket queue avoids the heap's log factor
#     per relaxation, which is what the many-ties test needs

import os
from collections import deque
from heapq import heappush, heappop

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DIAL_MAX_WEIGHT = 64


def main():
    names = os.listdir(INPUT_DIR)
    in_path = os.path.join(INPUT_DIR, names[0])
    case_id = names[0][:-3] if names[0].endswith(".in") else names[0]

    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- build CSR adjacency: head[u]..head[u+1] indexes edges of u ----
    e = nums[3:3 + 3 * m]
    us = e[0::3]
    head = [0] * (n + 1)
    for u in us:
        head[u + 1] += 1
    for i in range(n):
        head[i + 1] += head[i]
    to = [0] * m
    w = [0] * m
    cur = head[:-1][:]
    for u, v, wv in zip(us, e[1::3], e[2::3]):
        j = cur[u]
        to[j] = v
        w[j] = wv
        cur[u] = j + 1

    # ---- group queries by source; answer s == t at once ----
    qp = 3 + 3 * m
    ans = [-1] * q
    # sources: dict s -> dict t -> list of query indices
    by_src = {}
    for qi in range(q):
        s = nums[qp + 2 * qi]
        t = nums[qp + 2 * qi + 1]
        if s == t:
            ans[qi] = 0
            continue
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    if by_src:
        dist = [0] * n          # valid only where seen[node] == mark
        seen = [0] * n
        mark = 0
        push = heappush
        pop = heappop
        dial = m == 0 or max(w) <= DIAL_MAX_WEIGHT
        for s, targets in by_src.items():
            mark += 1
            remaining = len(targets)
            dist[s] = 0
            seen[s] = mark
            if dial:
                # Dial buckets: distance -> deque of nodes at that distance;
                # keys is a heap of distances with a live bucket. Nodes are
                # settled in nondecreasing distance order, exactly as in
                # Dijkstra; a bucket is drained fully before moving on, so
                # zero-weight edges into the same bucket are handled.
                buckets = {0: deque((s,))}
                keys = [0]
                while keys and remaining:
                    d = pop(keys)
                    b = buckets.get(d)
                    if not b:
                        continue
                    while b:
                        u = b.popleft()
                        if dist[u] != d:
                            continue
                        lst = targets.get(u)
                        if lst is not None:
                            for qi in lst:
                                ans[qi] = d
                            del targets[u]
                            remaining -= 1
                            if remaining == 0:
                                break
                        start = head[u]
                        end = head[u + 1]
                        for i in range(start, end):
                            v = to[i]
                            nd = d + w[i]
                            if seen[v] != mark or nd < dist[v]:
                                dist[v] = nd
                                seen[v] = mark
                                bb = buckets.get(nd)
                                if bb is None:
                                    buckets[nd] = deque((v,))
                                    push(keys, nd)
                                else:
                                    bb.append(v)
                    del buckets[d]
                    if remaining == 0:
                        break
                continue
            heap = [(0, s)]
            while heap:
                du, u = pop(heap)
                # A heap entry is stale exactly when a better distance for u
                # was pushed later; dist[u] only ever changes in this run.
                if du != dist[u]:
                    continue
                lst = targets.get(u)
                if lst is not None:
                    for qi in lst:
                        ans[qi] = du
                    del targets[u]
                    remaining -= 1
                    if remaining == 0:
                        break
                start = head[u]
                end = head[u + 1]
                for i in range(start, end):
                    v = to[i]
                    nd = du + w[i]
                    if seen[v] != mark or nd < dist[v]:
                        dist[v] = nd
                        seen[v] = mark
                        push(heap, (nd, v))

    out_path = os.path.join(OUTPUT_DIR, case_id + ".out")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write("\n".join(map(str, ans)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
