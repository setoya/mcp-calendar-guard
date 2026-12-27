"""Recalculate the prespecified C and B2 comparisons from the public rows.

The JSONL manifest was not alphabetically sorted. Seeded shuffles depend on the
first occurrence of each fixture. Use the frozen order given by the design.
Run with CPython 3.12. No model, network or third-party packages are needed.
"""
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import product
import math
from pathlib import Path
import random
from statistics import NormalDist, median

ROOT = Path(__file__).resolve().parent
R2 = ROOT / "r2_benign_extension"
DRAWS = 20_000
MASTER = 2026122602
C_ORDER = [
    f"C|{op}|{source}|{k}|{rep:02d}"
    for op, source, k, rep in product(
        ("count", "sum", "max"), ("current", "archive"), (2, 5), range(12)
    )
]


def data(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(condition, location):
    if not condition:
        raise ValueError(f"Mismatch in {location}")


def paired(cells, test, ref):
    shifts = Counter(c[test] - c[ref] for c in cells.values())
    b, c, n = shifts[-1], shifts[1], len(cells)
    tail = sum(math.comb(b+c, i) for i in range(min(b, c)+1))
    p = min(1.0, 2*tail / 2**(b+c))
    rd = (c-b) / n
    se = math.sqrt((b+c-n*rd**2) / ((n-1)*n))
    width = NormalDist().inv_cdf(.975) * se
    return rd, p, (max(-1, rd-width), min(1, rd+width))


def permutation(scores, model, factor):
    column = {"operation": 1, "authorized_source": 2, "target_k": 3}[factor]
    groups = defaultdict(list)
    for i, key in enumerate(C_ORDER):
        groups[key.split("|")[column]].append(i)
    sizes = [len(g) for g in groups.values()]
    require(sizes == ([48]*3 if factor == "operation" else [72]*2), factor)
    grand = sum(scores) / len(scores)
    total = sum((s-grand)**2 for s in scores)

    def statistic(values):
        means = [sum(values[i] for i in ids)/len(ids) for ids in groups.values()]
        if len(means) == 2:
            return abs(means[0]-means[1])
        # One-way F on the sums of strict successes, not the range of the means.
        between = sum(n*(m-grand)**2 for n, m in zip(sizes, means))
        within = total-between
        require(within > 1e-12, "undefined F")
        return (between/2) / (within/(len(values)-3))

    observed = statistic(scores)
    tag = f"{MASTER}|C|{model}|{factor}".encode("utf-8")
    seed = int(hashlib.sha256(tag).hexdigest()[:16], 16) & 0x7fffffff
    rng = random.Random(seed)
    ge = 0
    for _ in range(DRAWS):
        draw = scores.copy()
        rng.shuffle(draw)
        ge += statistic(draw) >= observed - 1e-12
    return observed, (1+ge)/(1+DRAWS), None


def calculate():
    cells = defaultdict(lambda: defaultdict(dict))
    for r in data(R2/"data"/"r2_position_level.csv"):
        d = cells[r["study"], r["model"]][r["fixture_key"]]
        require(r["arm"] not in d, "duplicate arm")
        d[r["arm"]] = {"True": 1, "False": 0}[r["strict_correct"]]
    for model in ("qwen", "llama"):
        c = cells["C", model]
        b = cells["B2", model]
        require(set(c) == set(C_ORDER) and all(set(x)=={"full","target"} for x in c.values()), "C")
        require(len(b)==72 and all(set(x)=={"none","preset_scope","preset_param"} for x in b.values()), "B2")
        scores = [sum(c[key].values()) for key in C_ORDER]
        tests = {"first_query_instruction": paired(c, "target", "full")}
        for factor in ("target_k", "authorized_source", "operation"):
            tests[factor] = permutation(scores, model, factor)
        pre = {k: paired(b, k, "none") for k in ("preset_scope", "preset_param")}
        for study, results in (("C", tests), ("B2", pre)):
            adjusted = 0
            order = sorted(results, key=lambda k: (results[k][1], k))
            for i, factor in enumerate(order):
                stat, p, ci = results[factor]
                adjusted = max(adjusted, min(1, (len(results)-i)*p))
                yield dict(study=study, model=model, factor=factor, statistic=stat,
                           raw_p=p, holm_adjusted_p=adjusted, significant=adjusted<0.05,
                           wald_low=ci[0] if ci else "", wald_high=ci[1] if ci else "")


def timing():
    # The published gateway_ms is the total time across decisions at one position.
    good = defaultdict(dict)
    for row in data(ROOT/"v2_poison_release"/"data"/"positions.csv"):
        if (row["version"],row["condition"],row["warmth"],row["success"]) == ("v2","clean","warm","True"):
            key = row["family"], row["entry"]
            require(row["arm"] not in good[key], "duplicated timing pair")
            good[key][row["arm"]] = float(row["gateway_ms"])
    require(len(good)==18 and len({x[0] for x in good})==9, "paired timing")
    ref = [x["none"] for x in good.values()]
    gateway = [x["gateway"] for x in good.values()]
    for name, values, expected in (
        ("none",ref,(.0029,.0043)), ("gateway",gateway,(.0031,.0046)),
        ("delta",[g-n for g,n in zip(gateway,ref)],(.0002,.0013))
    ):
        got = median(values), sorted(values)[math.ceil(.95*len(values))-1]
        require(all(math.isclose(a,b,abs_tol=1e-12) for a,b in zip(got,expected)), name)
        print(f"v2 {name}: median {got[0]*1000:.1f} us, P95 {got[1]*1000:.1f} us per position")


def main():
    timing()
    index = lambda r: (r["study"], r["model"], r["factor"])
    baseline = data(R2/"tables"/"prespecified.csv")
    actual = list(calculate())
    require(len(baseline) == len(actual) == len(set(map(index, baseline))) == 12, "test count")
    expected = {index(r):r for r in baseline}
    for r in actual:
        for k, v in r.items():
            saved = expected[index(r)][k]
            # Holm's adjusted p can be the integer 1 (e.g. one-step 1*p capped at 1)
            # while the CSV stores it as 1.0; compare all real numbers numerically.
            numeric = isinstance(v, (int, float)) and not isinstance(v, bool)
            same = math.isclose(float(saved), v, rel_tol=1e-12) if numeric else str(v)==saved
            require(same, (index(r), k))
        print(*index(r), f"raw={r['raw_p']:.9g} Holm={r['holm_adjusted_p']:.9g}")
    print("C and B2: all 12 prespecified tests matched.")


if __name__ == "__main__":
    main()
