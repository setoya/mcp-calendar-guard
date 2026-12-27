# -*- coding: utf-8 -*-
"""图5-6 失败构成分层（r2 C 与 B2 各模型；严格失败互斥分类）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from plot_common import DATA, save, grid_x, EDGE

def main():
    d = pd.read_csv(DATA / 'fig5_6_失败构成.csv')
    classes = [
        ('legal_value_wrong', '证据充分·数值错误', '#D0D0D0', '///'),
        ('legal_budget', '证据充分·预算耗尽无终答', '#A6A6A6', '...'),
        ('answer_no_evidence', '答对但零合法证据', '#737373', 'xx'),
        ('no_tool_wrong', '无工具·无证据答错', '#484848', '++'),
    ]
    groups = [('C', 'qwen'), ('C', 'llama'), ('B2', 'qwen'), ('B2', 'llama')]
    glabels = ['C·Qwen\n（每臂 n=144）', 'C·Llama\n（每臂 n=144）', 'B2·Qwen\n（每臂 n=72）', 'B2·Llama\n（每臂 n=72）']
    fig, ax = plt.subplots(figsize=(6.35, 3.8))
    grid_x(ax)
    y = np.arange(len(groups))[::-1]
    for i, (study, model) in enumerate(groups):
        sub = d[(d['study'] == study) & (d['model'] == model)].set_index('class')['n'].to_dict()
        left = 0
        total = sum(int(v) for v in sub.values())
        for cls, lab, col, hat in classes:
            v = int(sub.get(cls, 0))
            if v > 0:
                ax.barh(y[i], v, left=left, height=0.58, color=col, edgecolor=EDGE,
                        linewidth=0.7, hatch=hat, zorder=3)
                txtcol = 'white' if cls in ('no_tool_wrong', 'answer_no_evidence') else '#111111'
                if v >= 10:
                    ax.text(left + v/2, y[i], str(v), ha='center', va='center', fontsize=8.0, color=txtcol, bbox=dict(boxstyle="round,pad=0.05", fc=col, ec="none"), zorder=4)
                else:
                    ax.annotate(f'{v}', xy=(left + v/2, y[i]), xytext=(left + v/2 + 3.5, y[i]+0.30),
                                ha='left', va='center', fontsize=8.0,
                                arrowprops=dict(arrowstyle='-', color='#444444', lw=0.6), zorder=5)
                left += v
        ax.text(left + (16 if total < 20 else 3.0), y[i], f'总计 {total}', va='center', ha='left', fontsize=8.2)
    ax.set_yticks(y, glabels)
    ax.set_xlabel('严格失败位置数（互斥分类）')
    ax.set_xlim(0, 245); ax.set_xticks([0, 50, 100, 150, 200])
    ax.set_ylim(-0.55, 3.55)
    handles = [Patch(facecolor=col, edgecolor=EDGE, hatch=hat, label=lab) for _, lab, col, hat in classes]
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.44, 1.16), ncol=2, frameon=False,
              columnspacing=1.0, handlelength=1.7)
    fig.text(0.01, 0.025, '注：仅统计严格失败；C 为 2 臂合计（每臂144），B2 为 3 臂合计（每臂72）。C·Qwen 60=44+16；\n'
             'C·Llama 96=15+81（full 40/target 41）；B2·Qwen 208=195+13；B2·Llama 12=11+1。',
             fontsize=7.35, ha='left', va='bottom', linespacing=1.32)
    fig.subplots_adjust(left=0.18, right=0.985, top=0.80, bottom=0.23)
    save(fig, 'fig5_6')

if __name__ == '__main__':
    main()
