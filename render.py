"""将两张实验图输出到 reproduced/。"""
import hashlib
import warnings

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager, pyplot as plt

import plot_original as original
import verify


def render():
    verify.check_files()
    rows = verify.verify()
    original.KEYS.clear()
    for r in rows:
        if r["metric"] not in (*verify.BINARY, "interception"):
            continue
        key = (int(r["version"][1]), verify.MODELS[r["model"]], r["protocol"], r["entry"],
               r["condition"], r["arm_or_direction"], r["metric"])
        verify.require(key not in original.KEYS, f"Duplicate plot input {key}")
        values = dict(r)
        for name in ("numerator", "known_n", "value", "ci_low", "ci_high"):
            convert = int if name in ("numerator", "known_n") else float
            values[name] = convert(r[name]) if r[name] else None
        original.KEYS[key] = values
    folder = verify.ROOT / "reproduced"
    verify.require(not folder.is_symlink() and folder.resolve().parent == verify.ROOT, "Output directory")
    folder.mkdir(exist_ok=True)
    original.HERE = folder
    candidates = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC",
                  "PingFang SC", "WenQuanYi Zen Hei"]
    installed = set(font_manager.get_font_names())
    font = next((name for name in candidates if name in installed), None)
    if not font:
        raise SystemExit("未找到中文字体，请安装微软雅黑或 Noto Sans CJK SC。")
    print("Font:", font)
    style = original.style

    def local_style(plt):
        style(plt)
        plt.rcParams["font.sans-serif"] = [font, "DejaVu Sans"]

    original.style = local_style
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error", message="Glyph .* missing from font.*")
            original.figures(plt)
    finally:
        original.style = style
    for src in sorted((verify.ROOT / "figures").glob("*.png")):
        result = folder / src.name
        identical = src.read_bytes() == result.read_bytes()
        print(result.name, hashlib.sha256(result.read_bytes()).hexdigest(),
              "一致" if identical else "图片字节不同，请核对字体和 Matplotlib 版本")


if __name__ == "__main__":
    render()
