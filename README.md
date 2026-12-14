# Minimum Vertex Cover — Fast Exact Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/regret-1029/minimum-vertex-cover/rank.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/regret-1029/minimum-vertex-cover/reward.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Competition: https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd
Competition page: https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd

Exact minimum vertex cover sizes for batches of up to 64 graphs with up
to 40 vertices each, in pure Python 3.13 (standard library only).

## How it works

The answer for a graph is `N` minus the size of a maximum independent
set. That size is computed exactly:

1. **Kernelisation** — isolated vertices are taken, and a leaf is always
   taken into the independent set while its only neighbour is excluded;
   this is repeated until every remaining vertex has degree at least 2
   (it solves trees and forests outright).
2. **Component splitting** — disconnected components are solved apart
   and summed.
3. **Branch and bound** — each remaining component is solved as a
   maximum clique in the complement graph (Tomita-style): candidates
   are coloured greedily over bitmasks (each colour class is a clique in
   the original graph, so the colour number bounds any independent set
   in the coloured prefix), branched on in reverse colour order, and
   pruned whenever the incumbent — seeded by a minimum-degree greedy
   independent set — cannot be beaten.

Duplicate or reversed edge lines are harmless: adjacency is stored as
bitmasks, so re-adding an edge changes nothing.

## Input / output

The program reads the only `<id>.in` file in `$MAKEFUN_INPUT_DIR`
(default `/input`) and writes `<id>.out` in `$MAKEFUN_OUTPUT_DIR`
(default `/output`). If no such file exists it reads the batch from
standard input and writes answers to standard output, so the sample can
be checked with:

```sh
python3 main.py < sample.txt
```

Input format: line 1 is `T`; each graph is a line `N M` followed by `M`
edge lines `u v`. Output is one integer per graph, in input order.

## Verification

- All three public examples (brief example, 64 edge cases, 38-graph
  practice test) match the reference outputs exactly.
- Cross-checked against brute force on 668 random and structured small
  graphs (N up to 17, densities 0 to 1).
- Stress: 64 random 40-vertex graphs per batch solve in roughly
  20–110 ms locally depending on density (worst: 4–5-regular), including
  parsing; a batch of 64 complete graphs with every edge listed twice
  takes about 48 ms.

## License

MIT — see [LICENSE](LICENSE).
