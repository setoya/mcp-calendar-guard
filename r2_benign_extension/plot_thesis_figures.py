# -*- coding: utf-8 -*-
"""重绘论文全部图（fig3_1、fig3_2、fig5_1–fig5_8）。

只读本目录 data/ 下由冻结结果离线复算得到的绘图数据，输出到 reproduced/；
不调用模型、不重跑实验、不改动任何原始数据。

依赖（见 requirements.txt）: numpy, pandas, matplotlib 以及一种中文字体
（Noto Sans SC / Microsoft YaHei / SimHei）。用法：

    python -B -X utf8 plot_thesis_figures.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE / 'scripts'


def main():
    scripts = sorted(SCRIPTS.glob('fig*.py'))
    if len(scripts) != 10:
        raise SystemExit('expected 10 scripts under %s' % SCRIPTS)
    for s in scripts:
        print('== running', s.name)
        subprocess.run([sys.executable, '-B', '-X', 'utf8', str(s)], check=True, cwd=str(HERE))
    print('done: %d scripts; figures in %s' % (len(scripts), HERE / 'reproduced'))


if __name__ == '__main__':
    main()
