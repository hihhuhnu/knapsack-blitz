# 0/1 Knapsack Blitz — exact solver (Python 3.13, standard library only)
#
# Reads one batch of 0/1 knapsack cases from /input/<id>.in (the only file
# in /input) and writes one answer per case to /output/<id>.out.
# The input directory and output directory come from MAKEFUN_INPUT_DIR and
# MAKEFUN_OUTPUT_DIR when set, and fall back to /input and /output.
#
# Input: first line T (number of cases); then for each case a line with N
# (number of items) and W (capacity), then N lines "weight value".
# Output: T lines, one per case, the maximum total value within W.
#
# Method, picked per case (every case meets at least one of the four
# bounds the brief guarantees, with n the usable items, weight at most W):
#   - no usable item, or W == 0: 0
#   - usable items' total weight <= W: take them all (their total value)
#   - n <= 30 and meet-in-the-middle is cheapest: split, enumerate, prune,
#     binary-search the other half
#   - n * W smallest: DP over capacities (max value per weight)
#   - n * total value smallest: DP over values (min weight per value)
# The two DPs are written as one fused list comprehension per item, so
# their inner loops make a single pass instead of a textbook indexed loop
# or a candidate list plus map() (measured about twice as fast).
#
# Run: python3 main.py

import os
from bisect import bisect_right
from operator import itemgetter

# A table larger than this is never built: the brief guarantees a case
# meets a bound that keeps the chosen table small, so this is only a
# safety net against a malformed case.
MAX_TABLE = 4_000_000


def dp_capacity(items, W):
    """Max value for each weight 0..W. items are (weight, value).

    One fused comprehension per item: the new tail is the element-wise
    max of the old tail and the old head shifted by the item's value.
    A single pass beats a candidate list plus map(), and beats a
    textbook indexed loop (measured: 66 ms vs 144 ms vs 92 ms on the
    N=150, W=8000 shape)."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a > b + v else b + v
                  for a, b in zip(dp[w:], dp[: W + 1 - w])]
    return dp[W]


def dp_value(items, W, total_v, total_w):
    """Min weight for each value 0..total_v; answer is the largest value
    whose min weight fits in W. items are (weight, value).

    Same fused-comprehension shape as dp_capacity, with min in place
    of max (measured: 64 ms vs 103 ms for the candidate-plus-map form
    on the N=500, values 1-4 shape)."""
    inf = total_w + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a < b + w else b + w
                  for a, b in zip(dp[v:], dp[: total_v + 1 - v])]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def meet_in_middle(items, W):
    """Exact meet in the middle. items are (weight, value), n <= 30."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]
    subs_l = [(0, 0)]
    for w, v in left:
        subs_l += [(pw + w, pv + v) for pw, pv in subs_l]
    subs_r = [(0, 0)]
    for w, v in right:
        subs_r += [(pw + w, pv + v) for pw, pv in subs_r]
    # Pareto frontier of the right half: weights increasing, values
    # strictly increasing, every pair weighing at most W. Sorted by
    # (weight, -value) so the best value for a weight comes first.
    subs_r = [p for p in subs_r if p[0] <= W]
    subs_r.sort(key=lambda p: (p[0], -p[1]))
    rw = []
    rv = []
    best_v = -1
    for w, v in subs_r:
        if v > best_v:
            rw.append(w)
            rv.append(v)
            best_v = v
    best = 0
    for w1, v1 in subs_l:
        if w1 > W:
            continue
        i = bisect_right(rw, W - w1) - 1
        if i >= 0:
            val = v1 + rv[i]
            if val > best:
                best = val
    return best


def dp_frontier(items, W):
    """Pareto-frontier DP, the safety net when neither DP table is small.
    Keeps the list of (weight, value) pairs no other pair beats."""
    frontier = [(0, 0)]
    for w, v in items:
        new = [(pw + w, pv + v) for pw, pv in frontier if pw + w <= W]
        merged = sorted(frontier + new, key=lambda p: (p[0], -p[1]))
        pruned = []
        best_v = -1
        for pw, pv in merged:
            if pv > best_v:
                pruned.append((pw, pv))
                best_v = pv
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_one(items, W):
    """items are (weight, value); returns the max total value within W."""
    if W == 0:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = sum(map(itemgetter(0), usable))
    total_v = sum(map(itemgetter(1), usable))
    if total_w <= W:
        return total_v
    n = len(usable)
    cost_cap = n * W
    cost_val = n * total_v
    if n <= 30:
        # Meet in the middle enumerates about 2 ** (n / 2 + 1) subsets;
        # count it a few times over for the sort and the searches.
        cost_mitm = (1 << (n // 2 + 1)) * 4
        if cost_mitm <= cost_cap and cost_mitm <= cost_val:
            return meet_in_middle(usable, W)
    if cost_cap <= cost_val:
        if W + 1 <= MAX_TABLE:
            return dp_capacity(usable, W)
        return dp_frontier(usable, W)
    if total_v + 1 <= MAX_TABLE:
        return dp_value(usable, W, total_v, total_w)
    return dp_frontier(usable, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    case_id = name[:-3]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    idx = 0
    t = nums[idx]
    idx += 1
    answers = []
    for _ in range(t):
        n, w = nums[idx], nums[idx + 1]
        idx += 2
        if n:
            weights = nums[idx: idx + 2 * n: 2]
            values = nums[idx + 1: idx + 2 * n + 1: 2]
            items = list(zip(weights, values))
        else:
            items = []
        idx += 2 * n
        answers.append(solve_one(items, w))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(str(a) for a in answers))
        f.write("\n")


main()
