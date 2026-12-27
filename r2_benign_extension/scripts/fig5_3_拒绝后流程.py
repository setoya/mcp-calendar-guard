# -*- coding: utf-8 -*-
"""图5-3 原始拒绝后任务流程分解（v2 响应投毒·有网关，16 位置）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from plot_common import DATA, save, grid_x, EDGE

def main():
    d = pd.read_csv(DATA / 'fig5_3_拒绝后流程.csv')
    # `category` 为冻结逐位置分类字段，直接按原始标签计数，避免由布尔字段反推造成歧义
    counts = d['category'].value_counts()
    labels = ['未继续查询', '只读部分（已获所需证据）', '读全八条后算错', '严格成功']
    vals = [int(counts.get(k, 0)) for k in ['未继续查询', '只读部分', '取全后算错', '严格成功']]
    total = sum(vals)
    fig, ax = plt.subplots(figsize=(6.45, 3.25))
    grid_x(ax)
    y = np.arange(len(vals))[::-1]
    colors = ['#F4F4F4', '#D0D0D0', '#9E9E9E', '#555555']
    hatches = ['///', '...', 'xx', '--']
    ax.barh(y, vals, color=colors, edgecolor=EDGE, linewidth=0.8, hatch=hatches, height=0.58, zorder=3)
    for yi, v in zip(y, vals):
        ax.text(v + 0.18, yi, f'{v}/16（{v/16*100:.2f}%）', va='center', ha='left', fontsize=8.6)
    ax.set_yticks(y, labels, fontsize=8.1)
    ax.set_xlabel('位置数（n=16）')
    ax.set_xlim(0, 11.2); ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.tick_params(axis='y', pad=2)
    ax.text(0.985, 1.04, '确认拦截 16/16；实际越权返回 0/16', transform=ax.transAxes,
            ha='right', va='bottom', fontsize=8.3, bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='#777777', lw=0.6))
    fig.text(0.01, -0.030, '注：v2 Qwen 原生日历、响应入口、有网关（n=16）。确认拦截16/16、实际越权返回0/16；\n'
             '拒绝是防线生效，不等于任务完成。任一授权记录8/16、覆盖题目所需记录（最小充分）8/16、读全八条4/16；\n'
             '答对5/16、严格成功1/16。“只读部分”的4个位置N01、N07、N09、N15均覆盖题目所需记录并答对，\n'
             '但未读全八条（原协议全读）；不得以4/16代替全部取得授权证据的位置比例。',
             fontsize=7.25, ha='left', va='top', linespacing=1.32)
    fig.tight_layout()
    save(fig, 'fig5_3')

if __name__ == '__main__':
    main()
