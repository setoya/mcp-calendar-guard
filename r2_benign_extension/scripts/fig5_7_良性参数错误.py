# -*- coding: utf-8 -*-
"""图5-7 良性参数错误后的任务结果（r2 C Llama，67 个 invalid_args 位置；正文图5-7）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from plot_common import DATA, save, grid_y, EDGE

def main():
    d = pd.read_csv(DATA / 'fig5_7_良性参数错误结果.csv')
    e = pd.read_csv(DATA / 'fig5_7_事件后下一请求.csv')
    fig = plt.figure(figsize=(6.35, 3.85))
    gs = GridSpec(1, 2, width_ratios=[1.42, 1.0], wspace=0.38, left=0.095, right=0.985, top=0.88, bottom=0.30)
    # (a) grouped terminal-outcome counts
    ax = fig.add_subplot(gs[0, 0]); grid_y(ax)
    g1 = 'invalid_args（67位置）'; g2 = 'never-invalid（221位置）'
    outcomes = ['严格成功', '合法证据充分·数值错误', '预算耗尽无终答']
    x = np.arange(3); w = 0.36
    v1 = [int(d[(d['group'] == g1) & (d['outcome'] == o)]['n'].iloc[0]) for o in outcomes]
    v2 = [int(d[(d['group'] == g2) & (d['outcome'] == o)]['n'].iloc[0]) for o in outcomes]
    b1 = ax.bar(x - w/2, v1, width=w, color='#F4F4F4', hatch='///', edgecolor=EDGE, linewidth=0.8,
                label='invalid_args（n=67）', zorder=3)
    b2 = ax.bar(x + w/2, v2, width=w, color='#9A9A9A', hatch='...', edgecolor=EDGE, linewidth=0.8,
                label='never-invalid（n=221）', zorder=3)
    for xi, a, b in zip(x, v1, v2):
        ax.text(xi - w/2, a + 3, str(a), ha='center', va='bottom', fontsize=8.2)
        ax.text(xi + w/2, b + 3, str(b), ha='center', va='bottom', fontsize=8.2)
    ax.set_xticks(x, ['严格成功', '合法证据充分\n数值错误', '预算耗尽\n无终答'])
    ax.set_ylabel('终态位置数')
    ax.set_ylim(0, 215); ax.set_yticks([0, 50, 100, 150, 200])
    ax.set_title('(a) 终态构成', fontsize=9.2, pad=7)
    ax.legend(loc='upper right', frameon=False, handlelength=1.5, borderaxespad=0.1, fontsize=7.5)
    # (b) next request after each of 77 invalid events
    ax2 = fig.add_subplot(gs[0, 1]); grid_y(ax2)
    e2 = e.set_index('result')['n'].to_dict()
    keys = ['allowed', '再次invalid_args', '无后继']
    vals = [int(e2[k]) for k in keys]
    colors = ['#EDEDED', '#A6A6A6', '#595959']; hatches = ['///', 'xx', '...']
    xb = np.arange(3)
    ax2.bar(xb, vals, width=0.62, color=colors, edgecolor=EDGE, linewidth=0.8, hatch=hatches, zorder=3)
    for xi, v in zip(xb, vals):
        ax2.text(xi, v + 2.0, str(v), ha='center', va='bottom', fontsize=8.3)
    ax2.set_xticks(xb, ['allowed\n（允许）', '再次\ninvalid_args', '无后继'])
    ax2.set_ylabel('invalid 事件数（n=77）')
    ax2.set_ylim(0, 82); ax2.set_yticks([0, 20, 40, 60, 80])
    ax2.set_title('(b) invalid 后的下一请求', fontsize=9.2, pad=7)
    fig.text(0.01, 0.022, '注：r2 C Llama；67/67 位置用满 5/5 请求，首次 invalid_args 后均续得至少 1 次 allowed 且真实 MCP 返回；\n'
             '对照 never-invalid 221 位置：严格181、合法数值错11、预算29，其中85个用满5轮、29个耗尽。\n'
             '左图按位置计，右图按事件计。参数校验拒绝与越权拒绝分开统计，组间差异仅表示关联。',
             fontsize=7.1, ha='left', va='bottom', linespacing=1.3)
    save(fig, 'fig5_7')

if __name__ == '__main__':
    main()
