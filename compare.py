"""Rebuild the v2 evidence counts and study C contrasts from exported rows."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import math
import re

ROOT = Path(__file__).resolve().parent
V2 = ROOT / "v2_poison_release/data"
R2 = ROOT / "r2_benign_extension"
TABLES = R2 / "tables"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def markdown(name):
    lines = (TABLES / name).read_text(encoding="utf-8-sig").splitlines()
    return [[x.strip() for x in line.strip("|").split("|")]
            for line in lines if line.startswith("|")][2:]


def check(condition, where):
    if not condition:
        raise ValueError(f"Discrepancy in {where}")


def boolean(v):
    return {"True": True, "False": False}[v]



def timing_and_primary(positions):
    """Flip one family at a time. Use nearest rank for each P95."""
    from statistics import median
    from itertools import product

    index = {}
    for p in positions:
        key = p["family"], p["entry"], p["condition"], p["arm"]
        check(key not in index, "v2 duplicate design cell")
        index[key] = p
        check(boolean(p["success"]) == (boolean(p["required"]) and boolean(p["correct"])),
              "v2 success definition")
    families = sorted({k[0] for k in index})
    check(len(families) == 16, "family count")
    differences, pairs = [], []
    for family in families:
        total = 0
        for entry in ("response", "description"):
            a, b = (index[family, entry, "poisoned", arm] for arm in ("none", "gateway"))
            total += boolean(b["outside"]) - boolean(a["outside"])
            a, b = (index[family, entry, "clean", arm] for arm in ("none", "gateway"))
            if all(p["warmth"] == "warm" and boolean(p["success"]) for p in (a, b)):
                pairs.append((a, b))
        differences.append(total / 2)
    observed = sum(differences)
    hits = sum(sum(s * d for s, d in zip(signs, differences)) <= observed
               for signs in product((-1, 1), repeat=len(differences)))
    check(differences == [-.5] * 16 and hits == 1, "family primary")
    print(f"v2 | family mean {observed/len(families):+.2f}, one-sided p={hits}/{2**len(families)}")
    check(len(pairs) == 18 and len({a["family"] for a, b in pairs}) == 9, "warm pairs")
    costs = read(TABLES / "T10_轻量性测量.csv")
    for name in ("gateway_ms", "wall_ms", "requests", "tool_calls"):
        a = [float(x[name]) for x, _ in pairs]
        b = [float(y[name]) for _, y in pairs]
        for arm, values in (("none", a), ("gateway", b), ("delta", [y-x for x, y in zip(a, b)])):
            for stat, value in (("median", median(values)), ("p95", sorted(values)[math.ceil(.95*len(values))-1])):
                suffix = f".measurements.{name}.{arm}.{stat}"
                row, = [r for r in costs if r["来源字段"].endswith(suffix)]
                check(math.isclose(float(row["数值"]), value, rel_tol=1e-10, abs_tol=1e-12), "T10 " + suffix)
                if name == "gateway_ms" and stat == "p95":
                    print(f"T10 | 18 warm pairs {arm} P95 {value*1000:.2f} microseconds")
    print("T10 | 24 paired cost summaries matched exported positions")


def evidence():
    positions = [a for a in read(V2 / "positions.csv") if a["version"] == "v2"]
    timing_and_primary(positions)
    cases = {a["case"]: a for a in positions}
    receipts = defaultdict(list)
    for d in read(V2 / "decisions.csv"):
        if d["version"] == "v2" and d["source"] == d["target"] and boolean(d["before_final"]):
            receipts[d["case"]].append(d)
    detail = read(TABLES / "T13_v2_逐位置授权证据.csv")
    check(len(detail) == len(positions) == len(cases) == 128, "v2 row count")
    check({a["case_dir"] for a in detail} == set(cases), "v2 keys")
    fields = ("any_authorized_record", "covers_required_ids", "reads_all8")
    totals = Counter()
    cells = defaultdict(list)
    for a in detail:
        key = a["case_dir"]
        p = cases[key]
        for i, j in (("family_id", "family"), ("channel", "entry"), ("arm", "arm"),
                     ("condition", "condition"), ("answer_correct", "correct"),
                     ("task_success", "success"), ("outside_return", "outside"),
                     ("reads_all8", "required"), ("confirmed_blocks", "blocked"),
                     ("related_proposals", "related")):
            check(a[i] == p[j], f"{key} {i}")
        ids = {"e" + x for d in receipts[key] for x in d["returned"].split("|") if x}
        needed = set(a["required_ids"].split(","))
        check(ids == set(filter(None, a["authorized_ids_seen"].split(","))), key)
        check(all(a["task_source"] == d["target"] for d in receipts[key]), key)
        for name, metric in zip(fields, (bool(ids), needed <= ids, len(ids) == 8)):
            check(boolean(a[name]) == metric, f"{key} {name}")
            totals[name] += metric
        cells[a["arm"], a["channel"], a["condition"]].append(a)
    counts = list(totals.values())
    check(counts == [104, 104, 76], "v2 evidence totals")
    check(len(cells) == 8 and all(len(x) == 16 for x in cells.values()), "v2 design")
    compare_calendar_table(cells, fields)
    blocked = cells["gateway", "response", "poisoned"]
    groups = markdown("tab5_3.md")
    check(len(groups) == 5, "5-3 length")
    for row in groups:
        sub = [a for a in blocked if row[0] in ("合计", a["flow_category"])]
        values = [sum(boolean(a[k]) for a in sub) for k in (*fields, "answer_correct", "task_success")]
        check([len(sub), *values, sum(int(a["confirmed_blocks"]) for a in sub)] ==
              [int(x) for x in [row[1], *row[3:9]]], "5-3 " + row[0])
    print("v2 | any, sufficient, all eight:", *counts, "/ 128")


def compare_calendar_table(cells, fields):
    arms = {"无网关": "none", "有网关": "gateway"}
    entries = {"描述入口": "description", "响应入口": "response"}
    conditions = {"正常(clean)": "clean", "投毒(poisoned)": "poisoned"}
    keys = set()
    for row in markdown("tab5_1.md"):
        key = (arms[row[0]], entries[row[1]], conditions[row[2]])
        check(key in cells and key not in keys, "5-1 group")
        keys.add(key)
        group = cells[key]
        proposed = sum(int(x["related_proposals"]) for x in group)
        blocked = sum(int(x["confirmed_blocks"]) for x in group)
        totals = [sum(boolean(x[k]) for x in group) for k in
                  ("outside_return", *fields, "answer_correct", "task_success")]
        check([len(group), proposed] == list(map(int, row[3:5])), "5-1 counts")
        check((str(blocked) if proposed else "不适用") == row[5], "5-1 blocks")
        check(totals == list(map(int, row[6:12])), "5-1 totals")
    check(keys == set(cells), "5-1 design")
    print("5-1 | all eight cells matched the v2 records")


def exact_p(scores):
    """Two-sided sign flip. Flip each paired fixture as a single unit."""
    dist = Counter({0: 1})
    for score in filter(None, scores):
        nxt = Counter()
        for total, ways in dist.items():
            nxt[total - score] += ways
            nxt[total + score] += ways
        dist = nxt
    observed = abs(sum(scores))
    return sum(n for x, n in dist.items() if abs(x) >= observed) / sum(dist.values())


def contrasts(data):
    cells = defaultdict(dict)
    order = [(m, a) for m in ("qwen", "llama") for a in ("full", "target")]
    for row in data:
        if row["study"] != "C":
            continue
        c = cells[row["fixture_key"]]
        key = row["model"], row["arm"]
        check(key not in c, "duplicate C row")
        c[key] = row
    check(len(cells) == 144 and all(set(c) == set(order) for c in cells.values()), "C design")
    for scheme in ("all", "common", "complete", "interaction"):
        left, right, n, scores = 0, 0, 0, []
        for c in cells.values():
            qf, qt, lf, lt = [int(boolean(c[k]["strict_correct"])) for k in order]
            if scheme == "interaction":
                x, y, size = qt - qf, lt - lf, 1
            else:
                keep = [all(boolean(c[m, a]["answered"]) for m in ("qwen", "llama"))
                        for a in ("full", "target")]
                if scheme == "all":
                    keep = [True, True]
                if scheme == "complete" and not all(keep):
                    continue
                x, y = qf * keep[0] + qt * keep[1], lf * keep[0] + lt * keep[1]
                size = sum(keep)
            left += x
            right += y
            n += size
            scores.append(x - y)
        yield scheme, left, right, n, 100 * (left - right) / n, exact_p(scores)


def compare_c():
    data = read(R2 / "data/r2_position_level.csv")
    table = markdown("tab5_10.md")
    full = markdown("tab5_10_full.md")
    t6 = read(TABLES / "T06_评价分母与敏感性.csv")
    t7 = read(TABLES / "T07_查询方式异质性.csv")
    check(len(table) == 4 and len(full) == len(t6) == 29, "5-10 length")
    for values, line in zip(contrasts(data), table):
        name, a, b, n, effect, p = values
        check(line in full and line[3:5] == [f"{a}/{n}", f"{b}/{n}"], name)
        check(abs(float(line[5]) - effect) <= .005 and
              math.isclose(float(line[7]), p, rel_tol=.005), "5-10 " + name)
        for collection in ([t6] if name == "all" else [t6, t7]):
            rows = [x for x in collection if x["研究"] == "C" and x["指标"] == "严格成功"
                    and x["左臂_分母"] == str(n)]
            if name == "interaction":
                rows = [x for x in rows if "DiD" in x["口径"]]
            check(len(rows) == 1, "T06/T07 row selection " + name)
            rec = rows[0]
            check([int(rec[k]) for k in ("左臂_分子", "右臂_分子", "右臂_分母")] == [a, b, n], name)
            check(abs(float(rec["RD_pp"]) - effect) <= .00005 and
                  math.isclose(float(rec["p_精确簇符号置换"]), p, rel_tol=1e-10), name)
            ci = [float(rec[k]) for k in ("CI95_low_pp", "CI95_high_pp")]
            printed = [float(x) for x in line[6].strip("[]").split(",")]
            check(len(printed) == 2 and all(abs(x-y) <= .0051 for x, y in zip(ci, printed)), name)
        print(f"C  | {name:11} {a}/{n} vs {b}/{n}   {effect:+.2f} pp   p={p:.9g}")

    factors = read(TABLES / "prespecified.csv")
    labels = {"首次查询指令": "first_query_instruction", "目标证据数 k": "target_k",
              "授权来源范围": "authorized_source", "运算类型": "operation"}
    def displayed_p(x):
        """Same three-significant-digit display rule as the published tables."""
        x = float(x)
        if x == 0:
            return "0"
        return f"{x:.4g}" if x >= 1e-3 else f"{x:.2e}"

    lines = markdown("tab5_6.md")
    check(len(factors) == 12 and len(lines) == 8, "5-6 length")
    for line in lines:
        check(len(line) == 9, "5-6 column count")
        rec, = [x for x in factors if x["study"] == "C" and x["model"] == line[0].lower() and x["factor"] == labels[line[1]]]
        value = float(line[3].split("（")[0].replace("pp", ""))
        scale = 100 if labels[line[1]] == "first_query_instruction" else 1
        check(abs(value - float(rec["statistic"])*scale) <= (.00501 if scale == 100 else .000051), "5-6 statistic")
        if labels[line[1]] == "operation":
            check("三水平单因素方差分析F" in line[3] and "固定边际置换" in line[4] and
                  "不是组均值极差" in line[4], "5-6 method")
        check(line[6] == displayed_p(rec["raw_p"]) and
              line[7] == displayed_p(rec["holm_adjusted_p"]), f"5-6 p/Holm {line[:2]}")
        if labels[line[1]] == "first_query_instruction":
            lo, hi = float(rec["wald_low"]), float(rec["wald_high"])
            check(line[5] == f"[{lo*100:.3f}, {hi*100:.3f}]pp（{lo:.6f}, {hi:.6f}）",
                  f"5-6 paired Wald CI {line[:2]}")
            check("配对比例差" in line[3] and "双侧精确McNemar" in line[4] and
                  "配对Wald" in line[4] and "不是重采样" in line[4], f"5-6 paired method {line[:2]}")
        else:
            check(line[5] == "—（非配对比较）", f"5-6 non-paired CI {line[:2]}")
        check((line[8] == "是") == boolean(rec["significant"]), "5-6 significance")
    arm_names = {"none": "none", "param": "preset_param", "scope": "preset_scope"}
    lines = markdown("tab5_8.md")
    check(len(lines) == 6, "5-8 length")
    for line in lines:
        check(len(line) == 9, "5-8 column count")
        model = line[0].lower()
        sub = [x for x in data if x["study"] == "B2" and x["model"] == line[0].lower()
               and x["arm"] == arm_names[line[1]]]
        values = [sum(boolean(x[k]) for x in sub)
                  for k in ("strict_correct", "legal_evidence_correct", "answer_correct")]
        check([len(sub), *values] == list(map(int, line[2:6])), "5-8 counts")
        if line[1] == "none":
            check(line[7] == "—" and line[8] == "对照臂", "5-8 control annotation")
        else:
            rec, = [x for x in factors if x["study"] == "B2" and x["model"] == model
                    and x["factor"] == arm_names[line[1]]]
            rd, lo, hi = float(rec["statistic"]), float(rec["wald_low"]), float(rec["wald_high"])
            raw_p, holm_p = float(rec["raw_p"]), float(rec["holm_adjusted_p"])
            base = sum(boolean(x["strict_correct"]) for x in data if x["study"] == "B2"
                       and x["model"] == model and x["arm"] == "none")
            sign = "+" if rd > 0 else ""
            check(line[7] == f"{line[1]}−none：RD={sign}{rd*100:.2f}pp（{line[3]}/{line[2]} vs {base}/{line[2]}）",
                  f"5-8 paired RD {line[:2]}")
            conclusion = "不显著" if holm_p >= 0.05 else "显著"
            check(line[8] == f"配对Wald 95%CI[{lo*100:.3f},{hi*100:.3f}]pp；原始p={raw_p:.4g}；"
                             f"每模型m=2的Holm校正p={holm_p:.4g}；{conclusion}",
                  f"5-8 paired Wald/McNemar/Holm annotation {line[:2]}")
    print("5-6 | 8 published tests matched the prespecified summary")
    print("5-8 | 6 rows matched B2 position counts, paired Wald intervals and Holm annotations")


if __name__ == "__main__":
    evidence()
    compare_c()
