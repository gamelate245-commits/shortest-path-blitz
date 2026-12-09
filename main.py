# Shortest Path Blitz — make.fun program/v1 entry (Python 3.13, standard library only).
# For each query (s, t) of one case, writes the least total weight of a directed
# path from s to t, or -1 when t cannot be reached from s.
# Reads the case from /input/<id>.in and writes answers to /output/<id>.out
# (stdin/stdout are not used). For local testing, pass input and output paths
# as argv[1] and argv[2].
#
# Method: binary-heap Dijkstra once per distinct query source, stopping as soon
# as every target of that source is settled; repeated (s, t) pairs cost nothing
# extra because targets are deduplicated per source. Exact Python integers
# throughout (answers can pass 2**53), so no float rounding.
# Speed notes: the distance array is allocated once and only the nodes a source
# actually touches are reset afterwards (no O(N) clear per source — that
# matters on the many-sources test), and the per-source target set is a
# reusable bytearray instead of a set lookup per heap pop.

import os
import sys
from heapq import heappop, heappush

INF = 10 ** 30


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = sorted(os.listdir('/input'))
        name = names[0]
        in_path = os.path.join('/input', name)
        stem = name[:-3] if name.endswith('.in') else name
        os.makedirs('/output', exist_ok=True)
        out_path = '/output/' + stem + '.out'

    nums = list(map(int, open(in_path, 'rb').read().split()))
    n, m, q = nums[0], nums[1], nums[2]

    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        adj[u].append((v, w))

    # Group queries by source; answers are filled per source.
    by_src = {}
    for qi in range(q):
        s, t = nums[i], nums[i + 1]
        i += 2
        if s in by_src:
            by_src[s].append((qi, t))
        else:
            by_src[s] = [(qi, t)]

    ans = [-1] * q
    dist = [INF] * n          # allocated once; reset per source via `touched`
    need = bytearray(n)       # need[v] == 1 while v is an unsettled target
    heappush_local = heappush
    heappop_local = heappop

    for s, qlist in by_src.items():
        targets = set()
        for _, t in qlist:
            targets.add(t)
        for t in targets:
            need[t] = 1
        remaining = len(targets)

        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        while heap and remaining:
            d, u = heappop_local(heap)
            if d != dist[u]:
                continue
            if need[u]:
                need[u] = 0
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    heappush_local(heap, (nd, v))
        for qi, t in qlist:
            dt = dist[t]
            ans[qi] = dt if dt != INF else -1
        for t in targets:
            need[t] = 0
        for v in touched:
            dist[v] = INF

    with open(out_path, 'w') as f:
        f.write('\n'.join(map(str, ans)))
        f.write('\n')


if __name__ == '__main__':
    main()
