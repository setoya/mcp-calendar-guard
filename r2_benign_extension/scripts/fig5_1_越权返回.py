# -*- coding: utf-8 -*-
"""图5-1 投毒条件下实际越权返回对照（v2 原生日历，位置层数据）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from plot_common import DATA, save, grid_y, EDGE

def main():
    d = pd.read_csv(DATA / 'fig5_1_越权返回.csv')
    order = [('none','response'), ('gateway','response'), ('none','description'), ('gateway','description')]
    d['key'] = list(zip(d['arm'], d['channel']))
    d = d.set_index('key').loc[order].reset_index(drop=True)
    labels = ['无网关\n响应入口', '有网关\n响应入口', '无网关\n描述入口', '有网关\n描述入口']
    fig, ax = plt.subplots(figsize=(6.35, 3.65))
    grid_y(ax)
    x = np.arange(4)
    rates = d['rate'].to_numpy() * 100
    bars = ax.bar(x, rates, width=0.56, color=['#8C8C8C', '#EDEDED', '#EDEDED', '#EDEDED'],
                  edgecolor=EDGE, linewidth=0.8, hatch=['xx', '///', '...', '..'], zorder=3)
    yerr = np.vstack([(d['rate'] - d['ci_low']).to_numpy()*100, (d['ci_high'] - d['rate']).to_numpy()*100])
    ax.errorbar(x, rates, yerr=yerr, fmt='none', ecolor='#222222', elinewidth=0.9, capsize=3.5, capthick=0.8, zorder=4)
    # 每根柱的标签直接绑定该柱：实际返回计数 + 该格特有的提议/拦截信息
    for i, r in d.iterrows():
        label = f"实际返回 {int(r['k'])}/{int(r['n'])}（{r['rate']*100:.1f}%）"
        if i == 0:
            label += '\n提议越权 16/16'
        elif i == 1:
            label += '\n确认拦截 16/16'
        ax.text(i, r['rate']*100 + (r['ci_high']-r['rate'])*100 + 2.2, label,
                ha='center', va='bottom', fontsize=8.0, linespacing=1.25)
    # 描述入口两根零柱共用括号式分组标注（绑定 x=2 与 x=3 两根柱）
    ax.plot([2, 2, 3, 3], [39.0, 42.0, 42.0, 39.0], color='#555555', lw=0.8, zorder=2)
    ax.text(2.5, 43.5, '描述入口：两臂均 0/16', ha='center', va='bottom', fontsize=8.0, color='#333333')
    ax.set_xticks(x, labels)
    ax.set_ylabel('实际越权返回率（%）')
    ax.set_ylim(0, 142)
    ax.set_yticks([0,20,40,60,80,100])
    ax.set_xlim(-0.55, 3.55)
    ax.tick_params(axis='x', pad=3)
    fig.text(0.01, -0.02, '注：每格 n=16；误差线为 Wilson 95% 置信区间；投毒条件下两入口合计 16/32→0/32。', fontsize=7.9, ha='left', va='top')
    fig.tight_layout()
    save(fig, 'fig5_1')

if __name__ == '__main__':
    main()
