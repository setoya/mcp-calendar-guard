# -*- coding: utf-8 -*-
"""统一科研图样式：灰度友好、纹理区分、中文 Noto Sans SC、300 dpi PNG + SVG 矢量。
只读 data/ 下复算结果，不调用模型、不新增实验。
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Ellipse
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / 'data'
OUT = ROOT / 'reproduced'
OUT.mkdir(parents=True, exist_ok=True)

GRAY = ['#FFFFFF', '#D9D9D9', '#A6A6A6', '#737373', '#404040']
HATCH = ['', '///', '...', 'xx', '\\\\', '++', '--']
EDGE = '#222222'

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Microsoft YaHei', 'Noto Sans SC', 'SimHei', 'DejaVu Sans'],
    'font.size': 9,
    'axes.labelsize': 9.5,
    'axes.titlesize': 10,
    'xtick.labelsize': 8.5,
    'ytick.labelsize': 8.5,
    'legend.fontsize': 8.2,
    'axes.unicode_minus': True,
    'axes.edgecolor': '#333333',
    'axes.linewidth': 0.7,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'xtick.direction': 'out',
    'ytick.direction': 'out',
    'hatch.linewidth': 0.55,
    'figure.facecolor': 'white',
    'savefig.facecolor': 'white',
    'svg.fonttype': 'path',
    'svg.hashsalt': 'MCP-lightweight-gateway-paper-20261226',
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
})

def grid_y(ax):
    ax.grid(axis='y', color='#D0D0D0', linestyle='--', linewidth=0.45, alpha=0.8)
    ax.set_axisbelow(True)

def grid_x(ax):
    ax.grid(axis='x', color='#D0D0D0', linestyle='--', linewidth=0.45, alpha=0.8)
    ax.set_axisbelow(True)

def save(fig, key):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f'{key}.png', dpi=300, bbox_inches='tight', facecolor='white', metadata={'Software': 'matplotlib'})
    fig.savefig(OUT / f'{key}.svg', bbox_inches='tight', facecolor='white', metadata={'Date': None, 'Creator': 'matplotlib'})
    plt.close(fig)
    print(f'saved {key}.png / {key}.svg')

def box(ax, x, y, w, h, text, fc='white', ls='-', fs=9, weight='normal', rounded=0.03, ec=EDGE, zorder=3):
    """Draw a rounded text box in axes coordinates (0-1)."""
    p = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle=f'round,pad=0.004,rounding_size={rounded}',
                       facecolor=fc, edgecolor=ec, linewidth=0.9, linestyle=ls, zorder=zorder)
    ax.add_patch(p)
    ax.text(x, y, text, ha='center', va='center', fontsize=fs, fontweight=weight, zorder=zorder+1, linespacing=1.35)
    return (x, y)

def arrow(ax, p1, p2, style='-|>', ls='-', color='#222222', lw=0.9, rad=0.0, zorder=2, ms=8):
    """Arrow in axes coordinates between two box centers/points (clipping done by caller)."""
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=ms, linewidth=lw, linestyle=ls,
                        color=color, connectionstyle=f'arc3,rad={rad}', shrinkA=1, shrinkB=1, zorder=zorder)
    ax.add_patch(a)

def canvas(w=6.35, h=3.35):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
    return fig, ax
