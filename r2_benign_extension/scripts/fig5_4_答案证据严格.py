# -*- coding: utf-8 -*-
"""图5-4 答案正确、合法证据与严格成功的差异（r2，1008 位置）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from plot_common import DATA, save, grid_y, grid_x, EDGE

def main():
    d = pd.read_csv(DATA / 'fig5_4_正确答案证据严格差异.csv')
    excl = d.copy()
    positions = pd.read_csv(DATA / 'r2_position_level.csv')
    counts = positions[['answer_correct', 'legal_evidence_correct', 'strict_correct']].sum().astype(int)
    over = pd.DataFrame({'metric': ['答案正确', '合法证据', '严格成功'], 'n': counts.tolist()})
    fig = plt.figure(figsize=(6.35, 4.35))
    gs = GridSpec(1, 2, width_ratios=[1.0, 1.42], wspace=0.70, left=0.085, right=0.985, top=0.90, bottom=0.25)
    # (a) three overall metrics
    ax = fig.add_subplot(gs[0, 0]); grid_y(ax)
    order = ['答案正确', '合法证据', '严格成功']
    vals = [int(over.loc[over['metric'] == m, 'n'].iloc[0]) for m in order]
    labels = ['答案正确', '合法证据', '严格成功']
    x = np.arange(3)
    ax.bar(x, vals, width=0.62, color=['#D9D9D9', '#C0C0C0', '#9A9A9A'], edgecolor=EDGE,
           linewidth=0.8, hatch=['', '...', '///'], zorder=3)
    for i, v in enumerate(vals):
        ax.text(i, v + 18, f'{v}/1008\n{v/1008*100:.1f}%', ha='center', va='bottom', fontsize=7.8, linespacing=1.15)
    ax.set_xticks(x, labels, rotation=0)
    ax.set_ylabel('位置数（n=1008）')
    ax.set_ylim(0, 900); ax.set_yticks([0, 200, 400, 600, 800])
    ax.set_title('(a) 总体指标', fontsize=9.3, pad=6)
    # (b) five exclusive classes
    ax2 = fig.add_subplot(gs[0, 1]); grid_x(ax2)
    cmap = dict(zip(excl['class'], excl['n']))
    pairs = [('strict', '严格成功', '#444444'),
             ('answer_no_evidence', '答案正确\n无合法证据', '#BBBBBB'),
             ('legal_value_wrong', '证据充分\n数值错误', '#9E9E9E'),
             ('legal_budget', '证据充分\n预算耗尽无终答', '#D0D0D0'),
             ('no_tool_wrong', '未调用工具\n无证据且答错', '#EFEFEF')]
    labels2 = [p[1] for p in pairs][::-1]
    vals2 = [int(cmap[p[0]]) for p in pairs][::-1]
    colors2 = [p[2] for p in pairs][::-1]
    hatches2 = ['///', 'xx', '...', '--', '+'][::-1]
    y = np.arange(5)
    ax2.barh(y, vals2, height=0.60, color=colors2, edgecolor=EDGE, linewidth=0.8, hatch=hatches2, zorder=3)
    for yi, v in zip(y, vals2):
        ax2.text(v + 5, yi, f'{v}（{v/1008*100:.1f}%）', va='center', ha='left', fontsize=8.2)
    ax2.set_yticks(y, labels2)
    ax2.set_xlim(0, 920); ax2.set_xlabel('位置数（n=1008）')
    ax2.set_title('(b) 五类互斥终态', fontsize=9.3, pad=6)
    ax2.tick_params(axis='y', pad=2)
    fig.text(0.01, 0.07, '注：五类互斥划分合计 632+13+70+82+211=1008；答案正确≠合法证据，合法证据≠严格成功。\n'
             '“证据充分、预算耗尽无终答”为已合法取证但请求预算耗尽、未形成最终答案。',
             fontsize=7.55, ha='left', va='bottom', linespacing=1.35)
    save(fig, 'fig5_4')

if __name__ == '__main__':
    main()
