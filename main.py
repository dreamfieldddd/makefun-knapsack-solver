import os, sys
from bisect import bisect_right

def solve_case(items, W):
    # items: list of (w, v) usable only (w <= W, v > 0 handled by caller choice)
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(items)
    cap = W if W < total_w else total_w
    cost_cap = n * cap
    cost_val = n * total_v
    # meet in the middle cost estimate
    use_mitm = n <= 34
    mitm_cost = (1 << (n // 2)) * 20 if use_mitm else None
    # pick cheapest
    method = 0  # 0 cap DP, 1 val DP, 2 mitm
    best = cost_cap
    if cost_val < best:
        best = cost_val; method = 1
    if use_mitm and mitm_cost < best:
        method = 2
    if method == 0:
        dp = [0] * (cap + 1)
        for wi, vi in items:
            if vi == 0:
                continue
            # slice sweep: the comprehension runs the inner loop at C speed
            dp[wi:] = [a if a >= b + vi else b + vi
                       for a, b in zip(dp[wi:], dp[:cap + 1 - wi])]
        return dp[cap]
    if method == 1:
        INF = 1 << 62
        dp = [INF] * (total_v + 1)
        dp[0] = 0
        cur_max = 0
        for wi, vi in items:
            if vi == 0:
                continue
            d = dp
            for val in range(cur_max, -1, -1):
                w0 = d[val]
                if w0 != INF:
                    nw = w0 + wi
                    nv = val + vi
                    if nw < d[nv]:
                        d[nv] = nw
            cur_max += vi
        ans = total_v
        while dp[ans] > W:
            ans -= 1
        return ans
    # meet in the middle
    half = n // 2
    left = items[:half]
    right = items[half:]
    def enum(part):
        out = [(0, 0)]
        for wi, vi in part:
            out += [(w + wi, v + vi) for (w, v) in out if w + wi <= W]
        return out
    L = enum(left)
    R = enum(right)
    R.sort()
    # prune R: keep Pareto-optimal (increasing w, strictly increasing v)
    pruned_w = []
    pruned_v = []
    best_v = -1
    for w, v in R:
        if v > best_v:
            pruned_w.append(w); pruned_v.append(v); best_v = v
    ans = 0
    for w, v in L:
        i = bisect_right(pruned_w, W - w) - 1
        if i >= 0:
            nv = v + pruned_v[i]
            if nv > ans:
                ans = nv
    return ans

def main():
    in_dir = "/input"
    out_dir = "/output"
    name = os.listdir(in_dir)[0]
    data = list(map(int, open(os.path.join(in_dir, name), "rb").read().split()))
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it); W = next(it)
        items = []
        for _ in range(n):
            w = next(it); v = next(it)
            if w <= W and v > 0:
                items.append((w, v))
            elif w <= W:
                pass  # zero-value items never help
        out.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out" if name.endswith(".in") else name + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
