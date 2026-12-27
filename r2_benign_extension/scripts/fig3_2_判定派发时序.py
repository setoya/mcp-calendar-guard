# -*- coding: utf-8 -*-
"""图3-2 网关判定与服务执行的时序（含拒绝路径；概念示意图，非实测时序数值）。"""
import matplotlib.pyplot as plt
from plot_common import save, canvas, box, arrow

def main():
    fig, ax = canvas(6.35, 5.15)
    # 五列表头等间距排布：左右边界 0.02/0.98，列间隙 0.04875，方框互不重叠
    xs = [0.0975, 0.30625, 0.515, 0.71875, 0.9125]
    names = ['用户任务', '模型', '宿主网关', 'MCP 服务', '宿主日志']
    widths = [0.155, 0.165, 0.155, 0.155, 0.135]
    ytop, ybot = 0.89, 0.075
    for x, name, w in zip(xs, names, widths):
        box(ax, x, 0.945, w, 0.07, name, fc=('#D9D9D9' if name == '宿主网关' else 'white'), fs=7.8,
            weight=('bold' if name == '宿主网关' else 'normal'))
        ax.plot([x, x], [ytop, ybot], color='#777777', lw=0.75, linestyle=(0, (3, 2.5)), zorder=1)

    def msg(x1, x2, y, text, ls='-', lw=0.95, ty=0.010, fs=7.2, color='#222222'):
        arrow(ax, (x1, y), (x2, y), ls=ls, lw=lw, color=color)
        ax.text((x1 + x2)/2, y + ty, text, ha='center', va='bottom', fontsize=fs,
                color=color, linespacing=1.15, bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.95), zorder=5)

    msg(xs[0], xs[1], 0.835, '下达任务', ty=0.008)
    msg(xs[1], xs[2], 0.775, '工具提议：tool_name + arguments（不可信）', ty=0.008)
    box(ax, xs[2], 0.695, 0.40, 0.080, '参数/范围校验 → 决策\n允许派发、参数拒绝或范围拒绝', fc='#F4F4F4', fs=7.2)
    # allowed path
    msg(xs[2], xs[3], 0.606, '允许分支：派发请求', ty=0.008)
    box(ax, xs[3], 0.535, 0.185, 0.072, '执行请求\n生成真实返回', fc='white', fs=7.2)
    msg(xs[3], xs[2], 0.452, '服务回传查询结果', ty=0.008)
    msg(xs[2], xs[4], 0.397, '记录派发决策及服务回执', ty=0.008, ls=(0, (1.5, 2)), fs=6.7)
    msg(xs[2], xs[1], 0.345, 'allowed 结果回传模型', ty=0.008)
    # reject / invalid path
    msg(xs[2], xs[1], 0.275, '拒绝分支：反馈拒绝原因，不派发', ls=(0, (4, 2)), ty=0.008, lw=1.0, color='#333333')
    msg(xs[2], xs[4], 0.225, '拒绝事件也入账', ls=(0, (1.5, 2)), ty=0.006, fs=6.8, color='#333333')
    # recovery note
    box(ax, 0.42, 0.135, 0.72, 0.105,
        '拒绝/错误作为工具结果回传；模型可重试、续查、续写或预算耗尽\n'
        '拒绝路径中服务不执行；拒绝不等于任务成功，也不自动恢复合法证据\n'
        '可能的终态包括形成终答和预算耗尽',
        fc='#F4F4F4', fs=6.85)
    fig.text(0.01, 0.004, '注：同次提议只走一个分支。服务另记收件与返回。确认拦截和越权返回由离线对账判定。', fontsize=7.0, ha='left', va='bottom')
    save(fig, 'fig3_2')

if __name__ == '__main__':
    main()
