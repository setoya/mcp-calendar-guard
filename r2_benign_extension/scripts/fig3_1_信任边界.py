# -*- coding: utf-8 -*-
"""图3-1 MCP 工具调用链路中的信任边界与轻量授权网关位置（概念示意图，非实验数据）。"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from plot_common import save, canvas, box, arrow

def main():
    fig, ax = canvas(6.35, 4.15)
    y, h = 0.78, 0.17
    box(ax, 0.090, y, 0.165, h, '用户任务\n只读日历查询', fc='#F4F4F4', fs=7.2)
    box(ax, 0.310, y, 0.175, h, '模型\n提出查询参数', fs=7.5)
    box(ax, 0.602, y, 0.224, h, '可信宿主\n轻量授权网关\n校验参数与范围', fc='#D9D9D9', fs=7.8, weight='bold')
    box(ax, 0.892, y, 0.192, h, 'MCP 服务\n只读虚构日历', fc='#F4F4F4', fs=7.5)
    for a,b in [(0.177,0.217),(0.403,0.485),(0.719,0.791)]:
        arrow(ax,(a,y),(b,y))
    ax.text(0.755,0.90,'仅允许时派发',ha='center',fontsize=7.3)
    ax.plot([0.448,0.448],[0.08,0.916], color='#222222',lw=1,linestyle=(0,(3,2)))
    ax.text(0.448,0.95,'信任边界', ha='center',fontsize=8)
    box(ax,0.207,0.32,0.377,0.24,'不可信工具内容\n工具描述与工具响应\n可影响模型的查询提议', fc='#F4F4F4',ls='--',fs=8)
    arrow(ax,(0.31,0.445),(0.31,0.691),ls='--')
    ax.text(0.295,0.56,'作为输入',ha='right',fontsize=7.3)
    box(ax,0.60,0.32,0.222,0.24,'宿主记录\n提议及决策\n派发状态',fs=7.8)
    box(ax,0.89,0.32,0.198,0.24,'服务日志\n查询收件\n返回记录',fs=7.8)
    for x in (0.60,0.89):
        arrow(ax,(x,0.69),(x,0.445),ls='--')
    ax.text(0.601,0.115,'按查询核对两侧记录',ha='left',fontsize=7.7)
    fig.text(0.01,0.045,'注：日历实验 v2 的网关臂。宿主独立保存用户授权。工具描述、工具响应和模型提议均不能扩大授权。\n'
             '网关拒绝的查询不派发。离线对账时还需核实服务未收到该查询。', fontsize=7.35,ha='left',linespacing=1.4)
    save(fig, 'fig3_1')

if __name__ == '__main__':
    main()
