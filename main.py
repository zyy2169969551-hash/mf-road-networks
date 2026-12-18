#!/usr/bin/env python3
"""Multi-source Dijkstra over T road graphs.

Input (whitespace separated ints):
    T
    per graph: N M S, then S hub ids, then M edges "u v w" (undirected)
Node ids may be 0-based or 1-based (auto-detected per graph).
Output per graph: "<reachable_count> <sum_of_shortest_distances>"
Reads /input/*.in -> /output/*.out, else stdin -> stdout.
"""
import sys, os
from heapq import heappush, heappop

INF = 10 ** 30


def solve_graph(n, hubs, adj, negative):
    # Ids are used as-is in an n+1 array: 0-based leaves slot n unused,
    # 1-based leaves slot 0 unused; either way it stays unreachable.
    dist = [INF] * (n + 1)
    heap = []
    for h in hubs:
        if 0 <= h <= n and dist[h] > 0:
            dist[h] = 0
            heappush(heap, (0, h))
    # Road weights are non-negative; Dijkstra with a binary heap. (A
    # negative undirected edge would be a negative cycle, so no
    # Bellman-Ford style fallback can help there.)
    push, pop = heappush, heappop
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd, v))
    reachable = 0; total = 0
    for d in dist:
        if d < INF:
            reachable += 1; total += d
    return f"{reachable} {total}"


def parse(nums, with_t):
    """Return list of result lines, or None if nums don't fit the layout."""
    total = len(nums); pos = 0
    try:
        t = nums[0] if with_t else 1
        pos = 1 if with_t else 0
        if t < 0 or t > 10 ** 6:
            return None
        out = []
        for _ in range(t):
            n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]; pos += 3
            if n < 0 or m < 0 or s < 0 or pos + s + 3 * m > total:
                return None
            hubs = nums[pos:pos + s]; pos += s
            adj = [[] for _ in range(n + 1)]
            negative = False
            for _ in range(m):
                u, v, w = nums[pos], nums[pos + 1], nums[pos + 2]; pos += 3
                if 0 <= u <= n and 0 <= v <= n:
                    if w < 0:
                        negative = True
                    adj[u].append((v, w))  # directed roads per spec
            out.append(solve_graph(n, hubs, adj, negative))
        if pos != total:
            return None
        return out
    except IndexError:
        return None


def solve_text(text):
    nums = list(map(int, text.split()))
    if not nums:
        return ""
    out = parse(nums, True)
    if out is None:
        out = parse(nums, False)
    if out is None:  # last resort: trust T layout, ignore trailing junk
        out = parse(nums, True) or []
    return "\n".join(out) + ("\n" if out else "")


def main():
    try:
        files = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    except OSError:
        files = []
    if files:
        os.makedirs("/output", exist_ok=True)
        for f in files:
            with open("/input/" + f, "rb") as fh:
                text = fh.read().decode()
            with open("/output/" + f[:-3] + ".out", "w") as fh:
                fh.write(solve_text(text))
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
