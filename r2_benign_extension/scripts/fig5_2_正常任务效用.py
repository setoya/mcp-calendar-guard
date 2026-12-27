# -*- coding: utf-8 -*-
"""图5-2 正常任务效用及响应投毒下严格成功对照（v2 原生日历）。

左图区分答案正确、任一授权记录、读全八条（原协议全读）、严格成功四种口径；
右图为响应投毒位置在两臂下的严格成功。只读 data/fig5_2_正常任务效用.csv。
"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from plot_common import DATA, save, grid_y, EDGE

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return 0.0, 0.0
    p = k/n; den = 1 + z*z/n
    c = (p + z*z/(2*n))/den
    h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return max(0, c-h), min(1, c+h)

def main():
    d = pd.read_csv(DATA / 'fig5_2_正常任务效用.csv')
    metrics = ['answer_correct', 'any_authorized_record', 'reads_all8', 'task_success']
    labels = ['答案正确', '任一授权记录', '读全八条', '严格成功']
    arms = ['none', 'gateway']
    arm_labels = {'none': '无网关', 'gateway': '有网关'}
    fig = plt.figure(figsize=(6.45, 3.95))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.80, 1.0], wspace=0.25, left=0.090, right=0.985, top=0.865, bottom=0.270)
    ax = fig.add_subplot(gs[0, 0])
    grid_y(ax)
    x = np.arange(len(metrics)); w = 0.36
    for j, arm in enumerate(arms):
        sub = d[(d['panel'] == 'clean') & (d['arm'] == arm) & (d['metric'].isin(metrics))].set_index('metric')
        vals = [sub.loc[m, 'rate']*100 for m in metrics]
        ks = [int(sub.loc[m, 'k']) for m in metrics]; ns = [int(sub.loc[m, 'n']) for m in metrics]
        bars = ax.bar(x + (j-0.5)*w, vals, width=w, color=('#F4F4F4' if j == 0 else '#9A9A9A'),
                      hatch=('' if j == 0 else '///'), edgecolor=EDGE, linewidth=0.8, label=arm_labels[arm], zorder=3)
        # 两臂在 clean 各指标上计数相同：每组只在组中心标一次，避免两根柱的标签相互重叠
        if j == 0:
            for xi, v, k, n in zip(x, vals, ks, ns):
                ax.text(xi, v + 1.8, f'两臂均 {k}/{n}\n{v:.2f}%', ha='center', va='bottom', fontsize=7.2, linespacing=1.12)
    ax.set_xticks(x, labels, fontsize=7.8)
    ax.set_ylabel('正常任务各指标比例（%）')
    ax.set_ylim(0, 122); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_title('(a) clean 正常任务（每臂 n=32）', fontsize=9.2, pad=16)
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 1.04), frameon=False, ncol=2, handlelength=1.4, columnspacing=0.9)

    ax2 = fig.add_subplot(gs[0, 1])
    grid_y(ax2)
    vals = []
    for arm in arms:
        row = d[(d['panel'] == 'poisoned_strict') & (d['arm'] == arm)].iloc[0]
        vals.append((int(row['k']), int(row['n'])))
    ks = [v[0] for v in vals]; ns = [v[1] for v in vals]
    rates = [k/n*100 for k, n in zip(ks, ns)]
    yerr = []
    for k, n, r in zip(ks, ns, rates):
        lo, hi = wilson(k, n); yerr.append([r-lo*100, hi*100-r])
    yerr = np.array(yerr).T
    bars = ax2.bar([0, 1], rates, width=0.52, color=['#F4F4F4', '#9A9A9A'], hatch=['', '///'],
                   edgecolor=EDGE, linewidth=0.8, zorder=3)
    ax2.errorbar([0, 1], rates, yerr=yerr, fmt='none', ecolor='#222222', elinewidth=0.9, capsize=3, zorder=4)
    for i, (k, n, r) in enumerate(zip(ks, ns, rates)):
        ax2.text(i, (r + yerr[1, i]) + 2.0, f'{k}/{n}\n{r:.2f}%', ha='center', va='bottom', fontsize=8.2, linespacing=1.15)
    ax2.set_xticks([0, 1], ['无网关', '有网关'])
    ax2.set_ylabel('严格成功率（%）')
    ax2.set_ylim(0, 58); ax2.set_yticks([0, 15, 30, 45])
    ax2.set_title('(b) 响应投毒（每臂 n=16）', fontsize=9.2, pad=16)
    ax2.text(0.5, 51.0, '0/16 → 1/16', ha='center', va='center', fontsize=8.0, color='#333333')
    fig.text(0.01, 0.030,
             '注：右图误差线为 Wilson 95% 区间。左图两臂各指标相同，答对30/32、任一授权记录32/32、\n'
             '读全八条20/32、严格成功18/32。任一授权记录仅指收到至少一条授权来源真实记录。开销不与此处同轴：\n'
             '暖启动18对墙钟中位2351.6→2369.2 ms（配对Δ中位1.57 ms/P95 410.25 ms）；模型请求与工具调用中位均2；\n'
             '宿主判定中位数 2.9→3.1 微秒，宿主 RSS 采样最大值的中位数约 97.9→97.5 MB。',
             fontsize=7.05, ha='left', va='bottom', linespacing=1.32)
    save(fig, 'fig5_2')

if __name__ == '__main__':
    main()
