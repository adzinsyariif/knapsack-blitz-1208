#!/usr/bin/env python3
"""Exact 0/1 knapsack solver (Python 3.13 stdlib only).

Reads the single batch file in /input, writes answers to /output/<id>.out.
Per case, picks the exact method that is fast under a bound the case meets:
all-fit sum, capacity DP, value DP, meet-in-the-middle, or a Pareto-frontier
pass (tried first, with an abort guard that falls back to the cheapest DP /
meet-in-the-middle when the frontier grows too large).
"""
import os
from bisect import bisect_right
from itertools import repeat
from operator import add


def solve_case(items, W):
    """items: list of (weight, value) with weight >= 1. Returns max value."""
    # Keep only usable items (weight <= W); value-0 items never help.
    usable = [(w, v) for (w, v) in items if w <= W and v > 0]
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    sum_w = 0
    sum_v = 0
    for w, v in usable:
        sum_w += w
        sum_v += v
    if sum_w <= W:
        return sum_v

    # Exact reduction: at most W//w items of weight w can fit, and among
    # them only the highest-valued ones can be in an optimal solution.
    # Sort by (weight, value); within a weight group keep the last k.
    usable.sort()
    kept = []
    sum_w2 = 0
    sum_v2 = 0
    i = 0
    while i < n:
        j = i
        wi = usable[i][0]
        while j < n and usable[j][0] == wi:
            j += 1
        k = W // wi
        lo = j - k if j - k > i else i
        for t in range(lo, j):
            w, v = usable[t]
            kept.append((w, v))
            sum_w2 += w
            sum_v2 += v
        i = j
    usable = kept
    n = len(usable)
    if sum_w2 <= W:
        return sum_v2
    sum_v = sum_v2

    cost_cap = n * W
    cost_val = n * sum_v
    cost_mitm = (1 << ((n + 1) // 2)) * 12 if n <= 30 else None
    budget = cost_cap if cost_cap <= cost_val else cost_val
    if cost_mitm is not None and cost_mitm < budget:
        budget = cost_mitm

    # Try the Pareto frontier first; it wins on most shapes. Abort to the
    # cheapest exact alternative if the frontier grows too large.
    ans = _pareto_guarded(usable, W, budget, n)
    if ans is not None:
        return ans
    if cost_mitm is not None and cost_mitm <= cost_cap and cost_mitm <= cost_val:
        return _mitm(usable, W, n)
    if cost_cap <= cost_val:
        return _dp_capacity(usable, W)
    if cost_val <= 2000000:
        return _dp_value(usable, sum_v, W)
    # Outside the stated bounds: fall back to the capacity DP.
    return _dp_capacity(usable, W)


def _pareto_guarded(items, W, budget, n):
    """Exact Pareto frontier over (weight, -value) pairs, value strictly
    increasing with weight. Returns the answer, or None to abort (caller
    falls back to the cheapest DP / meet-in-the-middle).

    Abort guard: one DP cell costs ~1 unit, one frontier pair ~6 units
    (measured). Abort when the projected pair work exceeds the budget,
    using both the peak frontier (x3, catches explosive growth early)
    and the average frontier (x6). For n <= 30 also cap the frontier
    outright: meet-in-the-middle bounds that shape instead.
    """
    hard_cap = 2048 if n <= 30 else 20000
    frontier = [(0, 0)]  # (weight, -value); sorted by weight, value desc
    cum = 0
    fmax = 1
    done = 0
    for w, v in items:
        cum += len(frontier)
        done += 1
        cand = [(fw + w, fnv - v) for (fw, fnv) in frontier if fw + w <= W]
        if cand:
            merged = sorted(frontier + cand)
            pruned = []
            best = 1  # -value strictly decreasing from here
            for fw, fnv in merged:
                if fnv < best:
                    best = fnv
                    pruned.append((fw, fnv))
            frontier = pruned
            if len(frontier) > fmax:
                fmax = len(frontier)
                if fmax > hard_cap:
                    return None
        if fmax * n * 3 > budget or (cum // done) * n * 6 > budget:
            return None
    return -frontier[-1][1]


def _dp_capacity(items, W):
    """DP over capacities. dp[x] = best value with weight at most x.
    C-speed inner step via map(add)/map(max) over slices."""
    dp = [0] * (W + 1)
    for w, v in items:
        # shifted[x] = dp[x] + v: value of reaching weight w+x via this item.
        shifted = list(map(add, dp[:W + 1 - w], repeat(v)))
        dp[w:] = list(map(max, dp[w:], shifted))
    return dp[W]


def _dp_value(items, sum_v, W):
    """DP over values. dp[x] = min weight achieving value x (INF if impossible)."""
    INF = float("inf")
    dp = [INF] * (sum_v + 1)
    dp[0] = 0
    for w, v in items:
        shifted = list(map(add, dp[:sum_v + 1 - v], repeat(w)))
        dp[v:] = list(map(min, dp[v:], shifted))
    best = 0
    for x in range(sum_v, -1, -1):
        if dp[x] <= W:
            best = x
            break
    return best


def _mitm(items, W, n):
    """Meet in the middle: split, enumerate subsets, prune dominated pairs."""
    mid = n // 2
    left = _subsets(items[:mid], W)
    right = _subsets(items[mid:], W)
    # right: sort by weight asc, value desc; keep Pareto-optimal pairs
    # (value strictly increasing, one pair per weight at most).
    right.sort(key=lambda p: (p[0], -p[1]))
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        rem = W - w
        i = bisect_right(rw, rem) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def _subsets(items, W):
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for (sw, sv) in subs if sw + w <= W]
    return subs


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, W)))
    return "\n".join(out) + "\n"


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        in_name = names[0]
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    result = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
