# -*- coding: utf-8 -*-
"""图5-8 评价口径改变后的排名敏感性（r2 C 设计模型；正文图5-8）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from plot_common import DATA, save, grid_y

def main():
    d = pd.read_csv(DATA / 'fig5_8_评价口径排名敏感性.csv')
    fig, ax = plt.subplots(figsize=(6.35, 3.95))
    grid_y(ax)
    x = np.arange(len(d))
    q = d['qwen_rate'].to_numpy()*100
    l = d['llama_rate'].to_numpy()*100
    ax.plot(x, q, color='#222222', marker='o', mfc='white', mec='#222222', ms=6.5, lw=1.5, ls='-', label='Qwen', zorder=3)
    ax.plot(x, l, color='#555555', marker='s', mfc='#999999', mec='#222222', ms=6.3, lw=1.5, ls='--', label='Llama', zorder=3)
    for i in range(len(d)):
        qoff = 14 if i == 0 else -31
        loff = -31 if i == 0 else 14
        ax.annotate(f"{int(d['qwen_k'][i])}/{int(d['qwen_n'][i])}\n{q[i]:.1f}%", xy=(i, q[i]), xytext=(0, qoff),
                    textcoords='offset points', ha='center', va='bottom' if qoff > 0 else 'top', fontsize=8.0)
        ax.annotate(f"{int(d['llama_k'][i])}/{int(d['llama_n'][i])}\n{l[i]:.1f}%", xy=(i, l[i]), xytext=(0, loff),
                    textcoords='offset points', ha='center', va='bottom' if loff > 0 else 'top', fontsize=8.0)
    ax.set_xticks(x, ['全部位置\n每模型 n=288', '共同终答\n每模型 n=207', '完整81簇\n每模型 n=162'])
    ax.set_ylabel('严格成功率（%）')
    ax.set_ylim(48, 106); ax.set_yticks([50, 60, 70, 80, 90, 100])
    ax.set_xlim(-0.35, 2.42)
    ax.text(2.26, q[-1], 'Qwen', ha='left', va='center', fontsize=8.4, fontweight='bold')
    ax.text(2.26, l[-1], 'Llama', ha='left', va='center', fontsize=8.4, fontweight='bold')
    fig.text(0.01, 0.015, '注：排除的 81 个非共同位置中，Qwen 严格成功 57/81、Llama 0/81。共同终答与完整81簇\n'
             '均按终答状态事后筛选。全体位置是预定分母，三种分母下的跨模型比较均为补充分析。',
             fontsize=7.5, ha='left', va='bottom', linespacing=1.32)
    fig.subplots_adjust(left=0.105, right=0.985, top=0.96, bottom=0.29)
    save(fig, 'fig5_8')

if __name__ == '__main__':
    main()
