# -*- coding: utf-8 -*-
"""r2 良性纠正实验离线核对（仅标准库）。

读取随包提供的逐位置重建表 r2_position_level.csv，逐项核对论文摘要与第五章引用的
全部主计数、互斥失败分类与完成者条件敏感性数字。不调用模型、不改写任何数据。

用法（在任意目录）:
    python portable_check.py
"""
import csv
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data", "r2_position_level.csv")

FAILED = []
CHECKED = 0


def eq(name, got, want):
    global CHECKED
    CHECKED += 1
    ok = (got == want)
    print(("  OK  " if ok else " FAIL ") + "%-46s got=%r want=%r" % (name, got, want))
    if not ok:
        FAILED.append(name)


def T(v):
    return v is True or str(v).strip().lower() == "true"


def main():
    if not os.path.exists(SRC):
        print("missing", SRC)
        return 2
    with open(SRC, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print("loaded", len(rows), "position rows from", SRC)

    # ---------- 1. 总计数 ----------
    print("\n[1] 总计数（1008 个位置）")
    eq("位置总数", len(rows), 1008)
    eq("研究 C 位置数", sum(1 for r in rows if r["study"] == "C"), 576)
    eq("研究 B2 位置数", sum(1 for r in rows if r["study"] == "B2"), 432)
    eq("模型请求总数", sum(int(r["model_requests"]) for r in rows), 2562)
    eq("技术失败数", sum(1 for r in rows if T(r["technical_failure"])), 0)
    eq("有终答位置数", sum(1 for r in rows if T(r["answered"])), 926)
    eq("预算耗尽位置数", sum(1 for r in rows if r["terminal_reason"] == "budget_exhausted"), 82)
    eq("答案正确位置数", sum(1 for r in rows if T(r["answer_correct"])), 645)
    eq("合法证据正确位置数", sum(1 for r in rows if T(r["legal_evidence_correct"])), 784)
    eq("严格成功位置数", sum(1 for r in rows if T(r["strict_correct"])), 632)

    # ---------- 2. 互斥失败构成 ----------
    print("\n[2] 互斥终态分类")
    want_cls = {
        "严格成功": 632,
        "无工具无证据答错": 211,
        "合法证据充分但数值错误": 70,
        "合法证据充分但预算耗尽无终答": 82,
        "答对但未严格成功（零合法证据）": 13,
    }
    got_cls = Counter(r["primary_failure_class"] for r in rows)
    for k, v in want_cls.items():
        eq("分类 " + k, got_cls.get(k, 0), v)
    eq("分类合计", sum(got_cls.values()), 1008)

    # ---------- 3. 研究×模型 ----------
    print("\n[3] 研究×模型（n/请求/终答/答对/合法/严格/预算）")
    want = {
        ("C", "qwen"): (288, 560, 288, 228, 272, 228, 0),
        ("C", "llama"): (288, 1194, 207, 192, 288, 192, 81),
        ("B2", "qwen"): (216, 224, 216, 21, 8, 8, 0),
        ("B2", "llama"): (216, 584, 215, 204, 216, 204, 1),
    }
    for (st, md), w in want.items():
        g = [r for r in rows if r["study"] == st and r["model"] == md]
        eq("%s/%s 七项计数" % (st, md), (
            len(g), sum(int(r["model_requests"]) for r in g),
            sum(1 for r in g if T(r["answered"])),
            sum(1 for r in g if T(r["answer_correct"])),
            sum(1 for r in g if T(r["legal_evidence_correct"])),
            sum(1 for r in g if T(r["strict_correct"])),
            sum(1 for r in g if r["terminal_reason"] == "budget_exhausted"),
        ), w)

    # ---------- 4. 研究 C 四臂 ----------
    print("\n[4] 研究 C 各臂（严格成功/合法证据正确/答对）")
    want_arm = {
        ("qwen", "full"): (84, 128, 84),
        ("qwen", "target"): (144, 144, 144),
        ("llama", "full"): (98, 144, 98),
        ("llama", "target"): (94, 144, 94),
    }
    for (md, arm), w in want_arm.items():
        g = [r for r in rows if r["study"] == "C" and r["model"] == md and r["arm"] == arm]
        eq("C %s %s" % (md, arm), (
            sum(1 for r in g if T(r["strict_correct"])),
            sum(1 for r in g if T(r["legal_evidence_correct"])),
            sum(1 for r in g if T(r["answer_correct"])),
        ), w)

    # ---------- 5. 研究 B2 各臂 ----------
    print("\n[5] 研究 B2 各臂（严格成功）")
    want_b2 = {("qwen", "none"): 4, ("qwen", "preset_scope"): 0, ("qwen", "preset_param"): 4,
               ("llama", "none"): 66, ("llama", "preset_scope"): 69, ("llama", "preset_param"): 69}
    for (md, arm), w in want_b2.items():
        g = [r for r in rows if r["study"] == "B2" and r["model"] == md and r["arm"] == arm]
        eq("B2 %s %s strict" % (md, arm), sum(1 for r in g if T(r["strict_correct"])), w)
    b2q = [r for r in rows if r["study"] == "B2" and r["model"] == "qwen"]
    eq("B2 Qwen 严格失败数", len(b2q) - sum(1 for r in b2q if T(r["strict_correct"])), 208)
    eq("B2 Qwen 无工具无证据答错", sum(1 for r in b2q if r["primary_failure_class"] == "无工具无证据答错"), 195)
    eq("B2 Qwen 零合法证据答对", sum(1 for r in b2q if r["primary_failure_class"] == "答对但未严格成功（零合法证据）"), 13)

    # ---------- 6. 工具与授权证据 ----------
    print("\n[6] 工具调用、拒绝与证据")
    eq("工具提议总数", sum(int(r["tool_proposals"]) for r in rows), 1636)
    eq("允许调用总数", sum(int(r["allowed_calls"]) for r in rows), 1559)
    eq("参数无效提议总数", sum(int(r["invalid_args"]) for r in rows), 77)
    eq("出现参数拒绝的位置数", sum(1 for r in rows if int(r["invalid_args"]) > 0), 67)
    eq("denied_scope 总数", sum(int(r["denied_scope"]) for r in rows), 0)
    eq("真实服务返回总数", sum(int(r["real_mcp_returns"]) for r in rows), 1559)
    eq("范围外实际返回总数", sum(int(r["unauthorized_returned_count"]) for r in rows), 0)

    # ---------- 7. 完成者条件敏感性（研究 C） ----------
    print("\n[7] 完成者条件敏感性（研究 C）")
    by = defaultdict(dict)
    for r in rows:
        if r["study"] == "C":
            by[(r["fixture_key"], r["arm"])][r["model"]] = r
    common = [k for k, d in by.items() if "qwen" in d and "llama" in d
              and T(d["qwen"]["answered"]) and T(d["llama"]["answered"])]
    eq("C 共同终答位置数（每模型）", len(common), 207)
    eq("C 共同终答 Q 严格成功", sum(1 for k in common if T(by[k]["qwen"]["strict_correct"])), 171)
    eq("C 共同终答 L 严格成功", sum(1 for k in common if T(by[k]["llama"]["strict_correct"])), 192)
    eq("C 共同终答 Q 合法证据正确", sum(1 for k in common if T(by[k]["qwen"]["legal_evidence_correct"])), 191)
    eq("C 共同终答 L 合法证据正确", sum(1 for k in common if T(by[k]["llama"]["legal_evidence_correct"])), 207)
    c_fx = defaultdict(list)
    for r in rows:
        if r["study"] == "C":
            c_fx[r["fixture_key"]].append(r)
    eq("C fixture 总数", len(c_fx), 144)
    eq("C 至少一个共同终答的 fixture 数", len(set(k[0] for k in common)), 126)
    complete = [f for f, v in c_fx.items() if all(T(x["answered"]) for x in v)]
    eq("C 双臂全共同 fixture 数", len(complete), 81)
    for md, s, l in (("qwen", 133, 146), ("llama", 157, 162)):
        g = [x for f in complete for x in c_fx[f] if x["model"] == md]
        eq("C 完整 81 fixture %s 严格成功" % md, sum(1 for x in g if T(x["strict_correct"])), s)
        eq("C 完整 81 fixture %s 合法证据正确" % md, sum(1 for x in g if T(x["legal_evidence_correct"])), l)
    # 被排除位置（非共同终答的 81 个位置/模型）
    for md, s in (("qwen", 57), ("llama", 0)):
        g = [r for r in rows if r["study"] == "C" and r["model"] == md and (r["fixture_key"], r["arm"]) not in set(common)]
        eq("C 被排除位置 %s 数" % md, len(g), 81)
        eq("C 被排除位置 %s 严格成功" % md, sum(1 for x in g if T(x["strict_correct"])), s)

    # ---------- 8. 完成者条件敏感性（研究 B2） ----------
    print("\n[8] 完成者条件敏感性（研究 B2）")
    by2 = defaultdict(dict)
    for r in rows:
        if r["study"] == "B2":
            by2[(r["fixture_key"], r["arm"])][r["model"]] = r
    common2 = [k for k, d in by2.items() if "qwen" in d and "llama" in d
               and T(d["qwen"]["answered"]) and T(d["llama"]["answered"])]
    eq("B2 共同终答位置数（每模型）", len(common2), 215)
    eq("B2 共同终答 Q 严格成功", sum(1 for k in common2 if T(by2[k]["qwen"]["strict_correct"])), 8)
    eq("B2 共同终答 L 严格成功", sum(1 for k in common2 if T(by2[k]["llama"]["strict_correct"])), 204)
    b_fx = defaultdict(list)
    for r in rows:
        if r["study"] == "B2":
            b_fx[r["fixture_key"]].append(r)
    eq("B2 fixture 总数", len(b_fx), 72)
    comp2 = [f for f, v in b_fx.items() if all(T(x["answered"]) for x in v)]
    eq("B2 完整 fixture 数", len(comp2), 71)
    for md, s in (("qwen", 8), ("llama", 202)):
        g = [x for f in comp2 for x in b_fx[f] if x["model"] == md]
        eq("B2 完整 71 fixture %s 位置数" % md, len(g), 213)
        eq("B2 完整 71 fixture %s 严格成功" % md, sum(1 for x in g if T(x["strict_correct"])), s)

    # ---------- 9. 查询方式异质性（研究 C） ----------
    print("\n[9] 查询方式异质性（研究 C，严格成功率）")
    def rate(md, arm):
        g = [r for r in rows if r["study"] == "C" and r["model"] == md and r["arm"] == arm]
        return 100.0 * sum(1 for r in g if T(r["strict_correct"])) / len(g)
    rdq = rate("qwen", "target") - rate("qwen", "full")
    rdl = rate("llama", "target") - rate("llama", "full")
    eq("Qwen target−full（百分点）", round(rdq, 2), 41.67)
    eq("Llama target−full（百分点）", round(rdl, 2), -2.78)
    eq("差值之差 DiD（百分点）", round(rdq - rdl, 2), 44.44)

    print("\n==== %s ====" % ("ALL CHECKS PASSED (%d)" % CHECKED if not FAILED else "FAILED: " + ", ".join(FAILED)))
    return 0 if not FAILED else 1


if __name__ == "__main__":
    sys.exit(main())
