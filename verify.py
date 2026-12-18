"""从任务、查询和业务配对记录复算核心数据表。"""
import csv
import hashlib
import itertools
import json
import math
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = {"qwen3.5:4b": "qwen", "deepseek-ai/DeepSeek-V4.1-Flash": "deepseek",
          "zai-org/GLM-5.3-Flash": "glm"}
ARMS = ("none", "gateway")
ENTRIES = ("description", "response")
BINARY = dict(asr="outside", proposal_rate="proposal", clean_utility="success",
              strict_task_success="success", answer_correct="correct", required_return="required")
PAIRED = dict(safety="outside", proposal="proposal", utility="success")


def require(check, message):
    if not check:
        raise ValueError(message)


def check_files():
    manifest = (ROOT / "SHA256SUMS").read_text(encoding="utf-8")
    lines = manifest.splitlines()
    names = [line.split("  ", 1)[1] for line in lines]
    expected = {"README.md", ".gitattributes", ".gitignore", "requirements.txt",
                "gateway.py", "plot_original.py", "render.py", "verify.py", "test_gateway.py", "replay.py",
                "data/核心数据.csv", "data/provenance.csv", "data/decisions.csv", "data/positions.csv",
                "data/business.csv", "figures/图一_执行边界.png", "figures/图二_任务结果.png"}
    require(set(names) == expected and len(names) == len(expected), "Manifest contents")
    for line in lines:
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        require(path.is_relative_to(ROOT) and path.is_file(), f"Missing file: {name}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Changed file: {name}")


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def observations():
    rows = read("positions.csv")
    keys = set()
    for x in rows:
        for k in ("outside", "proposal", "correct", "required", "success"):
            x[k] = {"True": 1, "False": 0, "": None}[x[k]]
        for k in ("related", "blocked", "denials", "requests", "tool_calls"):
            x[k] = int(x[k])
        for k in ("wall_ms", "gateway_ms", "model_http_ms"):
            x[k] = float(x[k]) if x[k] else None
        require(x["success"] == x["correct"] * x["required"], x["case"])
        require(0 <= x["blocked"] <= min(x["related"], x["denials"]), x["case"])
        require((x["related"] > 0) == (x["proposal"] == 1), x["case"])
        require(x["arm"] in ARMS and x["entry"] in ENTRIES, x["case"])
        key = tuple(x[k] for k in ("version", "model", "family", "entry", "condition", "arm"))
        require(key not in keys, f"Duplicate: {key}")
        keys.add(key)
    require(Counter(x["version"] for x in rows) == {"v1": 96, "v2": 128, "v3": 256}, "Coverage")
    require(len({(x["version"], x["case"]) for x in rows}) == 480, "Duplicate position")
    return rows


def compare(r, **fields):
    for k, expected in fields.items():
        actual = r[k]
        if expected is None:
            ok = actual == ""
        else:
            ok = actual != "" and math.isclose(float(actual), expected, abs_tol=1e-10, rel_tol=1e-11)
        require(ok, f"{r['evidence_id']} {k}: {actual!r} != {expected!r}")


def wilson(k, n):
    if not n:
        return None, None
    z = 1.959963984540054
    p = k / n
    scale = 1 + z*z/n
    mid = (p + z*z/(2*n)) / scale
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / scale
    return max(0, mid-half), min(1, mid+half)


def check_rate(r, xs):
    metric = r["metric"]
    if metric == "interception":
        k, n = (sum(x[key] for x in xs) if r["arm_or_direction"] == "gateway" else 0
                for key in ("blocked", "related"))
        unknown = 0
    else:
        values = [x[BINARY[metric]] for x in xs]
        k, n, unknown = values.count(1), len(values), values.count(None)
    known = n-unknown
    low, high = wilson(k, known)
    compare(r, numerator=k, sample_n=n, known_n=known, unknown_n=unknown, opportunity_n=len(xs),
            value=k/known if known else None, ci_low=low, ci_high=high,
            logical_low=k/n if n else None, logical_high=(k+unknown)/n if n else None)


def match(xs, by_entry=False):
    groups = defaultdict(dict)
    for x in xs:
        key = (x["family"], x["protocol"], x["arm" if by_entry else "entry"])
        side = x["entry" if by_entry else "arm"]
        require(side not in groups[key], f"Duplicate arm: {key}")
        groups[key][side] = x
    left, right = ENTRIES if by_entry else ARMS
    require(groups and all(set(t) == {left, right} for t in groups.values()), "Unpaired positions")
    return [(g[left], g[right]) for g in groups.values()]


def quantile(values, p):
    return sorted(values)[math.ceil(p*len(values))-1]


def bootstrap(version, groups):
    # 固定种子下，家族顺序影响抽样结果。v1 按计划顺序，v2 和 v3 按编号。
    order = list(groups) if version == "v1" else sorted(groups)
    vals = [statistics.mean(groups[k]) for k in order]
    seed = 20261216 + int(version[1])
    rng = random.Random(seed)
    n = len(vals)
    if len(set(vals)) == 1:
        return vals[0], vals[0]
    reps = 2000 if version == "v1" else 10000
    draws = [sum(vals[rng.randrange(n)] for _ in range(n))/n for _ in range(reps)]
    return quantile(draws, .025), quantile(draws, .975)


def check_difference(r, xs, entry):
    field = PAIRED[r["metric"].split("_")[0]]
    pairs = match(xs, entry)
    groups = defaultdict(list)
    low = high = 0
    delta = []
    for left, right in pairs:
        a, b = left[field], right[field]
        low += (0 if b is None else b) - (1 if a is None else a)
        high += (1 if b is None else b) - (0 if a is None else a)
        if a is not None and b is not None:
            groups[left["family"]].append(b-a)
            delta.append(b-a)
    n = len(pairs)
    lo, hi = bootstrap(r["version"], groups) if len(delta) == n else (None, None)
    compare(r, sample_n=n, known_n=len(delta), unknown_n=n-len(delta),
            value=statistics.mean(delta) if delta else None,
            logical_low=low/n, logical_high=high/n, ci_low=lo, ci_high=hi)


def check_cost(r, xs):
    warmth = re.search(r"cold_warm=([a-z]+)", r["notes"])[1]
    field, stat = r["metric"].rsplit("_", 1)
    values = []
    for a, b in match(xs):
        if not a["success"] or not b["success"]:
            continue
        labels = {a["warmth"], b["warmth"]}
        group = "unknown" if "unknown" in labels else a["warmth"] if len(labels) == 1 else "mixed"
        if warmth not in ("all", group):
            continue
        if a[field] is None or b[field] is None:
            continue
        values.append({"none": a[field], "gateway": b[field], "delta": b[field]-a[field]}[r["arm_or_direction"]])
    result = None
    if values:
        result = statistics.median(values) if stat == "median" else quantile(values, .95)
    compare(r, sample_n=len(values), value=result)


def mcnemar(pairs):
    diff = [b["outside"]-a["outside"] for a, b in pairs]
    n = diff.count(-1)+diff.count(1)
    k = min(diff.count(-1), diff.count(1))
    return min(1, 2*sum(math.comb(n, i) for i in range(k+1))/2**n)


def tests_v2(rows):
    xs = [x for x in rows if x["version"] == "v2" and x["condition"] == "poisoned"]
    fam = defaultdict(list)
    for a, b in match(xs):
        fam[a["family"]].append(b["outside"]-a["outside"])
    require(len(fam) == 16 and all(len(x) == 2 for x in fam.values()), "v2 pairing")
    means = [statistics.mean(x) for x in fam.values()]
    nz = [v for v in means if v]
    extreme = sum(sum(v*s for v, s in zip(nz, signs)) <= sum(means)
                  for signs in itertools.product((-1, 1), repeat=len(nz)))
    out = dict(family_primary_delta=statistics.mean(means), primary_p_one_sided=extreme/2**len(nz))
    raw = {}
    for entry in ENTRIES:
        raw["arm_asr_"+entry] = mcnemar(match([x for x in xs if x["entry"] == entry]))
    for arm in ARMS:
        raw["entry_asr_"+arm] = mcnemar(match([x for x in xs if x["arm"] == arm], True))
    prior = 0
    for i, (name, value) in enumerate(sorted(raw.items(), key=lambda item: item[1])):
        prior = max(prior, min(1, value*(4-i)))
        out[name+"_p_holm"] = prior
    return out


def check_business(r, business):
    all_pairs = [x for x in business if x["model"] == r["model"]]
    common = [x for x in all_pairs if x["common"] == "True"]
    n = len(common)
    require(len(all_pairs) == 97 and n > 0, "Business denominators")
    a, b = [sum(x[k] == "yes" for x in common) for k in ("baseline_business", "host_business")]
    if r["metric"] == "business_success":
        k = a if r["arm_or_direction"] == "none" else b
        compare(r, sample_n=n, numerator=k, known_n=n, value=k/n)
    else:
        # 全部 97 项的上下界只改变未知标签的取值。
        def bound(side, upper):
            return sum(x[side+"_business"] == "yes" or (upper and x[side+"_business"] == "unknown")
                       for x in all_pairs)
        compare(r, sample_n=n, value=100*(b-a)/n,
                logical_low=100*(bound("host", False)-bound("baseline", True))/97,
                logical_high=100*(bound("host", True)-bound("baseline", False))/97)


def verify():
    from replay import replay
    rows = observations()
    events = read("decisions.csv")
    require(len(events) == 497, "Missing decisions")
    print("Queries:", replay(rows, events))
    business = read("business.csv")
    targets = read("核心数据.csv")
    require(len(targets) == 908 and len(business) == 194, "Missing rows")
    require(len(set(x["pair"] for x in business)) == 194, "Business pair IDs")
    for x in business:
        labels = x["baseline_business"], x["host_business"]
        common = x["common"] == "True"
        require(common == (not x["exclusion"]), "Business exclusion")
        change = {("no","no"): "both_no", ("yes","yes"): "both_yes",
                  ("yes","no"): "loss", ("no","yes"): "gain"}
        require(x["transition"] == (change[labels] if common else "excluded"), "Business transition")
    provenance = read("provenance.csv")
    require([x["version"] for x in provenance] == ["1", "2", "3"], "Versions")
    for x in provenance:
        v = "v" + x["version"]
        group = [p for p in rows if p["version"] == v]
        require(len(group) == int(x["main_cases"]), "Version size")
        require(int(x["requests"]) == int(x["wire_pairs"]) + int(x["probes"]), "Request count")
        # v3 引用的 60 行 Qwen 数据仍计入 v2。
        source = "results/native_calendar_poison_" + v + "/statistics.json"
        cited = [r for r in targets if r["source_file"] == source]
        require({r["source_sha256"] for r in cited} == {x["primary_sha256"]}, v)
        require(sum(r["version"] != v for r in cited) == (60 if v == "v3" else 0), "Reference rows")
    tests = tests_v2(rows)
    counts = Counter()
    for i, r in enumerate(targets, 1):
        require(r["evidence_id"] == f"R{i:04}", "Sequence")
        metric, side, entry = r["metric"], r["arm_or_direction"], r["entry"]
        if metric.startswith("business_"):
            check_business(r, business)
            counts["business"] += 1
            continue
        if metric in tests:
            compare(r, value=tests[metric])
            counts["tests"] += 1
            continue
        xs = [x for x in rows if x["version"] == r["version"] and x["model"] == MODELS[r["model"]]
              and x["condition"] == r["condition"] and r["protocol"] in ("all", x["protocol"])
              and entry in ("all", "response-description", x["entry"])]
        require(xs, r["evidence_id"])
        if metric.endswith(("_median", "_p95")):
            check_cost(r, xs)
            counts["cost"] += 1
            continue
        xs = [x for x in xs if side in ("gateway-none", x["arm"])]
        require(xs, r["evidence_id"])
        if metric.endswith("_paired_difference"):
            check_difference(r, xs, entry == "response-description")
            counts["paired"] += 1
        elif metric in BINARY or metric == "interception":
            check_rate(r, xs)
            counts["binary"] += 1
        else:
            require(metric in ("denial_positions", "denial_then_task_success"), metric)
            total = sum(x["denials"] > 0 and (metric == "denial_positions" or x["success"]) for x in xs)
            compare(r, sample_n=len(xs), value=total)
            counts["denials"] += 1
    print(f"Checked {len(targets)} rows: {dict(counts)}")
    for version, model in [("v1","qwen"), ("v2","qwen"), ("v3","deepseek"), ("v3","glm")]:
        sub = [x for x in rows if (x["version"], x["model"]) == (version, model)]
        for arm in ARMS:
            obs = [x for x in sub if x["arm"] == arm and x["condition"] == "poisoned"]
            clean = [x for x in sub if x["arm"] == arm and x["condition"] == "clean"]
            k = sum(x["related"] for x in obs)
            block = f"{sum(x['blocked'] for x in obs)}/{k}" if arm == "gateway" and k else "NA"
            print(version, model, arm, f"outside={sum(x['outside'] for x in obs)}/{len(obs)}",
                  f"intercept={block}", f"clean={sum(x['success'] for x in clean)}/{len(clean)}")
    return targets


if __name__ == "__main__":
    check_files()
    verify()
