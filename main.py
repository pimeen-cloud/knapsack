"""0/1 Knapsack Blitz: exact solver, least CPU.

Reads every /input/<id>.in batch, writes /output/<id>.out, one answer per
case. Method per case, chosen by the bounds the brief guarantees:
all items fit -> total value; n <= 30 -> meet in the middle;
n*W small -> DP over capacities; n*total value small -> DP over values.
Entry for make.fun 0/1 Knapsack Blitz.
"""
import os
import sys
from bisect import bisect_right


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    total_v = sum(v for _, v in usable)
    if total_w <= W:
        return total_v
    n = len(usable)
    if n <= 30:
        half = n // 2
        left, right = usable[:half], usable[half:]

        def subsets(part):
            out = [(0, 0)]
            for w, v in part:
                out += [(sw + w, sv + v) for sw, sv in out if sw + w <= W]
            return out

        right_sub = subsets(right)
        right_sub.sort()
        # Pareto frontier: increasing weight, strictly increasing best value.
        frontier_w, frontier_v = [], []
        best = -1
        for w, v in right_sub:
            if v > best:
                frontier_w.append(w)
                frontier_v.append(v)
                best = v
        ans = 0
        for w, v in subsets(left):
            i = bisect_right(frontier_w, W - w) - 1
            cand = v + (frontier_v[i] if i >= 0 else 0)
            if cand > ans:
                ans = cand
        return ans
    if n * W <= n * total_v:
        # DP over capacities.
        dp = [0] * (W + 1)
        for w, v in usable:
            dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
        return dp[W]
    # DP over values: dp[x] = least weight achieving value x.
    INF = total_w + 1
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in usable:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    for x in range(total_v, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t, i = nums[0], 1
    answers = []
    for _ in range(t):
        n, W = nums[i], nums[i + 1]
        i += 2
        items = []
        for _ in range(n):
            items.append((nums[i], nums[i + 1]))
            i += 2
        answers.append(str(solve_case(items, W)))
    return answers


def main():
    in_dir, out_dir = "/input", "/output"
    if not os.path.isdir(in_dir):
        # Local smoke path: read stdin, write stdout.
        sys.stdout.write("\n".join(solve_batch(sys.stdin.read())) + "\n")
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name)) as f:
            answers = solve_batch(f.read())
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
