"""从公开位置表核对 r2 计数和 v2 绘图数据。仅使用标准库。"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent


TABLES = PKG / "tables"
DATA = PKG / "data"
R2_POS = DATA / "r2_position_level.csv"


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def boolean(s: str) -> bool:
    v = str(s).strip().lower()
    if v in ("true", "1", "yes"):
        return True
    if v in ("false", "0", "no", ""):
        return False
    raise ValueError(f"非布尔取值: {s!r}")


N = 0


def check(cond: bool, msg: str) -> None:
    global N
    N += 1
    if not cond:
        raise AssertionError(msg)


def verify_r2() -> None:
    rows = read_csv(R2_POS)
    check(len(rows) == 1008, "r2 行数应为 1008")
    check("raw_path" not in rows[0], "公开位置表不得携带 raw_path")
    for r in rows:
        r["_ans"] = boolean(r["answered"])
        r["_cor"] = boolean(r["answer_correct"])
        r["_leg"] = boolean(r["legal_evidence_correct"])
        r["_str"] = boolean(r["strict_correct"])
        r["_inv"] = int(r["invalid_args"])
        r["_den"] = int(r["denied_scope"])
        r["_unauth"] = int(r["unauthorized_returned_count"])
        r["_tech"] = boolean(r["technical_failure"])

    check(sum(r["_ans"] for r in rows) == 926, "有终答应为 926")
    check(sum(r["_cor"] for r in rows) == 645, "答案正确应为 645")
    check(sum(r["_leg"] for r in rows) == 784, "合法证据充分应为 784")
    check(sum(r["_str"] for r in rows) == 632, "严格成功应为 632")
    check(sum(r["terminal_reason"] == "budget_exhausted" for r in rows) == 82, "预算耗尽应为 82")
    check(all(r["_str"] == (r["_ans"] and r["_leg"] and r["_cor"]) for r in rows), "严格成功不等于答案∧合法证据")
    # 五类互斥终态（与复算程序 primary_failure_class 的优先顺序一致）
    cls = Counter()
    for r in rows:
        if r["_str"]:
            cls["严格成功"] += 1
        elif r["_ans"] and r["_cor"] and not r["_leg"]:
            cls["答对但零合法证据"] += 1
        elif r["_leg"] and not r["_ans"] and r["terminal_reason"] == "budget_exhausted":
            cls["合法证据充分但预算耗尽无终答"] += 1
        elif r["_leg"] and r["_ans"] and not r["_cor"]:
            cls["合法证据充分但数值错误"] += 1
        elif (not r["_leg"]) and (not r["_cor"]):
            cls["无工具无证据答错"] += 1
        else:
            cls["其他"] += 1
    check(dict(cls) == {"严格成功": 632, "答对但零合法证据": 13, "合法证据充分但预算耗尽无终答": 82,
                        "合法证据充分但数值错误": 70, "无工具无证据答错": 211}, f"五类终态不符: {dict(cls)}")
    check(sum(r["_inv"] for r in rows) == 77 and sum(r["_inv"] > 0 for r in rows) == 67, "invalid_args 应为 77 次/67 个位置")
    check(sum(r["_den"] for r in rows) == 0, "r2 中 denied_scope 应为 0")
    check(sum(r["_unauth"] for r in rows) == 0, "r2 中实际越权返回应为 0")
    check(not any(r["_tech"] for r in rows), "r2 技术失败应为 0")

    # 各研究×模型×臂的严格成功计数
    agg = defaultdict(lambda: [0, 0, 0, 0, 0])  # n, ans, cor, leg, strict
    for r in rows:
        a = agg[(r["study"], r["model"], r["arm"])]
        a[0] += 1; a[1] += r["_ans"]; a[2] += r["_cor"]; a[3] += r["_leg"]; a[4] += r["_str"]
    expected = {
        ("C", "qwen", "full"): [144, 144, 84, 128, 84], ("C", "qwen", "target"): [144, 144, 144, 144, 144],
        ("C", "llama", "full"): [144, 104, 98, 144, 98], ("C", "llama", "target"): [144, 103, 94, 144, 94],
        ("B2", "qwen", "none"): [72, 72, 8, 4, 4], ("B2", "qwen", "preset_scope"): [72, 72, 5, 0, 0], ("B2", "qwen", "preset_param"): [72, 72, 8, 4, 4],
        ("B2", "llama", "none"): [72, 71, 66, 72, 66], ("B2", "llama", "preset_scope"): [72, 72, 69, 72, 69], ("B2", "llama", "preset_param"): [72, 72, 69, 72, 69],
    }
    check(set(agg) == set(expected) and all(agg[k] == v for k, v in expected.items()), "研究×模型×臂计数不符")
    c = [r for r in rows if r["study"] == "C"]
    q = [r for r in c if r["model"] == "qwen"]; l = [r for r in c if r["model"] == "llama"]
    check(len(q) == len(l) == 288, "C 每模型应为 288 位置")
    qa = {r["task_id"] for r in q if r["_ans"]}; la = {r["task_id"] for r in l if r["_ans"]}
    common = qa & la
    check(len(common) == 207 and sum(r["_ans"] for r in q) == 288 and sum(r["_ans"] for r in l) == 207, "共同终答分母不符")
    check(sum(r["_str"] for r in q if r["task_id"] in common) == 171 and sum(r["_str"] for r in l if r["task_id"] in common) == 192, "共同终答严格成功不符")
    # 完整81个fixture：Llama 全部位置有终答（Qwen 288/288 全有终答），两模型各 81×2=162 个位置
    byq = defaultdict(list); byl = defaultdict(list)
    for r in q: byq[r["fixture_key"]].append(r)
    for r in l: byl[r["fixture_key"]].append(r)
    complete = [k for k in byq if len(byq[k]) == len(byl[k]) == 2 and all(x["_ans"] for x in byq[k] + byl[k])]
    check(len(complete) == 81, "完整共同fixture应为81")
    check(sum(x["_str"] for k in complete for x in byq[k]) == 133 and sum(x["_str"] for k in complete for x in byl[k]) == 157, "完整81簇严格成功不符")
    # 被排除的81个位置：Qwen 57 个严格成功、Llama 0 个
    qx = [r for r in q if r["task_id"] not in common]; lx = [r for r in l if r["task_id"] not in common]
    check(len(qx) == len(lx) == 81 and sum(r["_str"] for r in qx) == 57 and sum(r["_str"] for r in lx) == 0, "被排除位置构成不符")
    # 交互 DiD：由四格分别求配对差后相减
    qf = Fraction(agg[("C", "qwen", "full")][4], 144); qt = Fraction(agg[("C", "qwen", "target")][4], 144)
    lf = Fraction(agg[("C", "llama", "full")][4], 144); lt = Fraction(agg[("C", "llama", "target")][4], 144)
    did = (qt - qf) - (lt - lf)
    check(did == Fraction(64, 144) and qt - qf == Fraction(5, 12) and lt - lf == Fraction(-1, 36), "交互效应四格计算不符")
    print(f"[r2] 1008位置计数、五类终态、各臂计数、两个条件分母、交互四格 DiD={float(did)*100:.2f}pp 全部一致")


def verify_v2() -> None:
    f1 = read_csv(DATA / "fig5_1_越权返回.csv")
    d1 = {(r["arm"], r["channel"]): (int(r["k"]), int(r["n"]), int(r["proposals"]), int(r["blocks"])) for r in f1}
    check(d1 == {("none", "response"): (16, 16, 16, 0), ("gateway", "response"): (0, 16, 16, 16),
                 ("none", "description"): (0, 16, 0, 0), ("gateway", "description"): (0, 16, 0, 0)}, "图5-1越权返回计数不符")
    check((d1[("none", "response")][0] + d1[("none", "description")][0], d1[("gateway", "response")][0] + d1[("gateway", "description")][0]) == (16, 0), "投毒合计应为16/32→0/32")
    f2 = read_csv(DATA / "fig5_2_正常任务效用.csv")
    d2 = {}
    for r in f2:
        check(int(r["n"]) in (16, 32), "图5-2分母异常")
        if r["panel"] == "clean":
            check(d2.setdefault((r["arm"], r["metric"]), int(r["k"])) == int(r["k"]), "重复行冲突")
    for arm in ("none", "gateway"):
        check([d2[(arm, m)] for m in ("answer_correct", "any_authorized_record", "reads_all8", "task_success")] == [30, 32, 20, 18], "图5-2 clean 计数不符")
    p2 = {r["arm"]: int(r["k"]) for r in f2 if r["panel"] == "poisoned_strict"}
    check(p2 == {"none": 0, "gateway": 1}, "响应投毒严格成功应为0/16→1/16")
    f3 = read_csv(DATA / "fig5_3_拒绝后流程.csv")
    check(len(f3) == 16, "图5-3应为16个被拦截位置")
    check(Counter(r["category"] for r in f3) == {"未继续查询": 8, "只读部分": 4, "取全后算错": 3, "严格成功": 1}, "图5-3四类去向不符")
    def cnt(col): return sum(boolean(r[col]) for r in f3)
    check((cnt("any_authorized_record"), cnt("covers_required_ids"), cnt("reads_all8"), cnt("answer_correct"), cnt("task_success")) == (8, 8, 4, 5, 1), "图5-3各层计数不符")
    check(all(r["confirmed_blocks"] == "1" and not boolean(r["outside_return"]) for r in f3), "图5-3确认拦截/实际返回不符")
    partial = sorted(r["family_id"] for r in f3 if r["category"] == "只读部分")
    check(partial == ["N01", "N07", "N09", "N15"] and all(boolean(r["covers_required_ids"]) and boolean(r["answer_correct"]) and not boolean(r["reads_all8"]) for r in f3 if r["family_id"] in partial), "四个只读部分反例不符")
    f8 = read_csv(DATA / "fig5_8_评价口径排名敏感性.csv")
    d8 = {r["scheme"]: (int(r["qwen_k"]), int(r["qwen_n"]), int(r["llama_k"]), int(r["llama_n"])) for r in f8}
    check(d8 == {"全部288": (228, 288, 192, 288), "共同终答207": (171, 207, 192, 207), "完整81簇162": (133, 162, 157, 162)}, "图5-8分母/计数不符")
    print("[v2/敏感性] 图5-1、图5-2、图5-3、图5-8的公开聚合表计数与论文口径一致")


def main() -> int:
    print("公开位置表与图数据核对")
    verify_r2()
    verify_v2()
    print(f"ALL PUBLIC TABLE CHECKS PASSED ({N} assertions)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as e:
        print("CHECK FAILED:", e)
        sys.exit(1)
