"""Exact minimum vertex cover for batches of graphs with up to 40 vertices.

For each graph we compute a maximum independent set (the complement of a
minimum vertex cover) exactly:

* isolated vertices and leaves are removed by kernelisation (a leaf is
  always in some maximum independent set, together with excluding its
  neighbour);
* the remaining graph is split into connected components, solved apart;
* each component is solved by a Tomita-style branch and bound for a
  maximum clique in the complement graph, with a greedy colouring bound
  computed over bitmasks, seeded by a minimum-degree greedy independent
  set.

Input:  the only file in $MAKEFUN_INPUT_DIR (default /input), named
        <id>.in; the answers go to <id>.out in $MAKEFUN_OUTPUT_DIR
        (default /output).  If there is no such input file, the batch is
        read from standard input and answers written to standard output.
Format: T, then per graph "N M" followed by M edge lines "u v".
Output: one integer per graph, the minimum vertex cover size.
"""

import os
import sys

BITS = [1 << i for i in range(40)]


def greedy_lower_bound(adj, cand):
    """Size of a minimum-degree greedy independent set inside cand."""
    size = 0
    p = cand
    while p:
        m = p
        best_v = -1
        best_d = 99
        while m:
            low = m & -m
            v = low.bit_length() - 1
            m ^= low
            d = (adj[v] & p).bit_count()
            if d < best_d:
                best_d = d
                best_v = v
                if d <= 1:
                    break
        size += 1
        p &= ~(adj[best_v] | BITS[best_v])
    return size


def max_clique_complement(adj, verts, cand):
    """Maximum independent set size of the subgraph induced by cand.

    Equivalently a maximum clique in the complement graph, found by
    branch and bound: candidates are coloured greedily (bitset colouring,
    vertices ordered by increasing degree in the original graph) and
    branched on in reverse colour order, pruning whenever the current
    clique plus the colour bound cannot beat the incumbent.
    """
    order = sorted(verts, key=lambda v: (adj[v] & cand).bit_count())
    pos = {}
    for i, v in enumerate(order):
        pos[v] = i
    # Adjacency in the complement graph, relabelled to 0..len(verts)-1.
    hadj = [0] * len(order)
    for i, v in enumerate(order):
        nb = cand & ~adj[v] & ~BITS[v]
        mask = 0
        while nb:
            low = nb & -nb
            nb ^= low
            mask |= BITS[pos[low.bit_length() - 1]]
        hadj[i] = mask
    best = [greedy_lower_bound(adj, cand)]
    bits = BITS

    def expand(cands, cur, hadj=hadj, best=best, bits=bits):
        # Greedy colouring of cands in the complement graph: each colour
        # class is an independent set there (a clique in the original),
        # so a clique inside the first i+1 ordered vertices has size at
        # most colours[i].
        seq = []
        colours = []
        uncoloured = cands
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                low = avail & -avail
                v = low.bit_length() - 1
                seq.append(v)
                colours.append(colour)
                uncoloured &= ~low
                avail &= ~low & ~hadj[v]
        rest = cands
        for i in range(len(seq) - 1, -1, -1):
            if cur + colours[i] <= best[0]:
                return
            v = seq[i]
            rest &= ~bits[v]
            new = rest & hadj[v]
            if new:
                expand(new, cur + 1)
            elif cur + 1 > best[0]:
                best[0] = cur + 1

    expand((1 << len(order)) - 1, 0)
    return best[0]


def independence_number(adj, n):
    """Exact size of a maximum independent set of the graph adj."""
    total = 0
    stack = [(1 << n) - 1]
    while stack:
        cand = stack.pop()
        # Kernelise: take every isolated vertex, and repeatedly take a
        # leaf (excluding its only neighbour) -- both are always safe.
        while cand:
            m = cand
            leaf = -1
            leaf_nb = 0
            isolated = 0
            while m:
                low = m & -m
                v = low.bit_length() - 1
                m ^= low
                nb = adj[v] & cand
                d = nb.bit_count()
                if d == 0:
                    isolated |= low
                elif d == 1:
                    leaf = v
                    leaf_nb = nb
            if isolated:
                total += isolated.bit_count()
                cand &= ~isolated
                continue
            if leaf >= 0:
                total += 1
                cand &= ~(BITS[leaf] | leaf_nb)
                continue
            break
        if not cand:
            continue
        # Split off one connected component if the graph is disconnected.
        low = cand & -cand
        comp = low
        frontier = low
        while frontier:
            nb = 0
            m = frontier
            while m:
                bit = m & -m
                m ^= bit
                nb |= adj[bit.bit_length() - 1]
            frontier = nb & cand & ~comp
            comp |= frontier
        if comp != cand:
            stack.append(comp)
            stack.append(cand & ~comp)
            continue
        verts = []
        m = cand
        while m:
            low = m & -m
            verts.append(low.bit_length() - 1)
            m ^= low
        total += max_clique_complement(adj, verts, cand)
    return total


def solve_batch(data):
    """Answers (minimum vertex cover sizes) for one input batch."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    bits = BITS
    idx = 1
    out = []
    for _ in range(nums[0]):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[idx]
            v = nums[idx + 1]
            idx += 2
            adj[u] |= bits[v]
            adj[v] |= bits[u]
        out.append(str(n - independence_number(adj, n)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    in_name = None
    try:
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                in_name = name
                break
    except OSError:
        in_name = None
    if in_name is None:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, in_name), "rb") as fh:
        answers = solve_batch(fh.read())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, in_name[:-3] + ".out"), "w") as fh:
        fh.write(answers)


if __name__ == "__main__":
    main()
