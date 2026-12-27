# -*- coding: utf-8 -*-
"""图5-5 查询方式与模型交互效应（r2 C 设计；事后探索）。"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from plot_common import DATA, save, grid_y

def main():
    d = pd.read_csv(DATA / 'fig5_5_查询方式模型交互.csv')
    fig, ax = plt.subplots(figsize=(6.35, 3.9))
    grid_y(ax)
    xpos = {'qwen': 0, 'llama': 1}
    offsets = {'full': -0.05, 'target': 0.05}
    styles = {
        'full': dict(marker='o', mfc='white', ls='--', color='#333333', label='full（全量路径）'),
        'target': dict(marker='s', mfc='#777777', ls='-', color='#222222', label='target（目标路径）'),
    }
    for cond in ['full', 'target']:
        xs, ys, lo, hi = [], [], [], []
        for m in ['qwen', 'llama']:
            hit = d[(d['model'].astype(str).str.lower() == m) & (d['arm'].astype(str).str.lower() == cond)]
            r = hit.iloc[0]
            xs.append(xpos[m] + offsets[cond]); ys.append(float(r['rate'])*100)
            lo.append(float(r['ci_low'])*100); hi.append(float(r['ci_high'])*100)
        ys = np.array(ys)
        st = styles[cond]
        ax.errorbar(xs, ys, yerr=np.vstack([ys-np.array(lo), np.array(hi)-ys]), fmt=st['marker'], ms=6.2,
                    mfc=st['mfc'], mec='#222222', mew=0.9, color=st['color'], ls=st['ls'], lw=1.35,
                    capsize=3.2, elinewidth=0.85, label=st['label'], zorder=3)
        for m, x, y in zip(['qwen', 'llama'], xs, ys):
            row = d[(d['model'].astype(str).str.lower() == m) & (d['arm'].astype(str).str.lower() == cond)].iloc[0]
            txt = f"{int(row['k'])}/{int(row['n'])}\n{y:.2f}%"
            # Qwen 标签紧邻各自点：target 放上方偏右，full 放左下方外侧；
            # Llama target−full 两线在点附近相交，标签改置下方两侧并用细引线绑定。
            if m == 'qwen' and cond == 'target':
                ax.text(x + 0.12, y + 5.8, txt, ha='left', va='center', fontsize=7.8, linespacing=1.15,
                        bbox=dict(boxstyle='round,pad=0.16', fc='white', ec='none', alpha=0.92), zorder=6)
            elif m == 'qwen' and cond == 'full':
                ax.text(x - 0.10, y - 6.2, txt, ha='right', va='center', fontsize=7.8, linespacing=1.15,
                        bbox=dict(boxstyle='round,pad=0.16', fc='white', ec='none', alpha=0.92), zorder=6)
            elif m == 'llama' and cond == 'full':
                ax.annotate(txt, xy=(x, y), xytext=(0.86, 56.3), ha='right', va='center', fontsize=7.8, linespacing=1.15,
                            bbox=dict(boxstyle='round,pad=0.16', fc='white', ec='none', alpha=0.94), zorder=6,
                            arrowprops=dict(arrowstyle='-', color='#555555', lw=0.65, shrinkA=2, shrinkB=4))
            else:  # llama, target
                ax.annotate(txt, xy=(x, y), xytext=(1.10, 59.0), ha='left', va='center', fontsize=7.8, linespacing=1.15,
                            bbox=dict(boxstyle='round,pad=0.16', fc='white', ec='none', alpha=0.94), zorder=6,
                            arrowprops=dict(arrowstyle='-', color='#555555', lw=0.65, shrinkA=2, shrinkB=4))
    ax.text(0, 111.0, 'Qwen：target−full  +41.67pp', ha='center', fontsize=8.3, fontweight='bold')
    ax.text(1, 111.0, 'Llama：target−full  −2.78pp', ha='center', fontsize=8.3, fontweight='bold')
    ax.set_xticks([0, 1], ['Qwen', 'Llama'])
    ax.set_xlim(-0.46, 1.46)
    ax.set_ylim(48, 117)
    ax.set_yticks([50, 60, 70, 80, 90, 100])
    ax.set_ylabel('严格成功率（%）')
    ax.set_xlabel('模型（r2 C 设计，每臂 n=144）')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.19), ncol=2, frameon=False, handlelength=2.2, columnspacing=1.8)
    fig.text(0.01, 0.015, '注：误差线为 Wilson 95%CI。交互差由未舍入的计数计算，(60 + 4)/144 ≈ +44.44 个百分点。\n'
             '精确簇符号置换 $p ≈ 4.76\\times 10^{-12}$。交互为事后探索，不改变 C 设计预注册主结论。',
             fontsize=7.35, ha='left', va='bottom', linespacing=1.32)
    fig.subplots_adjust(left=0.105, right=0.985, top=0.96, bottom=0.34)
    save(fig, 'fig5_5')

if __name__ == '__main__':
    main()
