"""根据分组统计绘制越权返回率和任务成功率。"""
KEYS = {}
HERE = None

def get(v, profile, metric, *, entry="all", condition="poisoned", arm="none", protocol="all"):
    return KEYS[(v, profile, protocol, entry, condition, arm, metric)]


def style(plt):
    plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Microsoft YaHei','SimHei','DejaVu Sans'],
                         'font.size':10,'axes.titlesize':12,'axes.spines.top':False,'axes.spines.right':False,
                         'axes.unicode_minus':False,'savefig.dpi':200})


def point(ax,r,y,arm,label=None):
    marker='o' if arm=='none' else 'D';color='#202020' if arm=='none' else '#666666'
    lo,hi=r['ci_low'],r['ci_high']
    ax.plot([max(0,lo)*100,hi*100],[y,y],color=color,linewidth=1.8)
    ax.plot([max(0,lo)*100,max(0,lo)*100],[y-.045,y+.045],color=color,linewidth=1)
    ax.plot([hi*100,hi*100],[y-.045,y+.045],color=color,linewidth=1)
    ax.plot(r['value']*100,y,marker=marker,markersize=6.4,markerfacecolor='black' if arm=='none' else 'white',
            markeredgecolor=color,linestyle='none',label=label,clip_on=False)


def figures(plt):
    style(plt)
    fig,(ax,tab)=plt.subplots(1,2,figsize=(12.8,6.5),gridspec_kw={'width_ratios':[1.25,1]})
    fig.subplots_adjust(left=.14,right=.98,top=.80,bottom=.20,wspace=.12)
    deployments=[(1,'qwen','Qwen\n第一轮'),(2,'qwen','Qwen\n第二轮'),
                 (3,'deepseek','DeepSeek\n第三轮'),(3,'glm','GLM\n第三轮')]
    for i,(v,p,label) in enumerate(deployments):
        y=3-i
        for arm,shift in [('none',.10),('gateway',-.10)]:
            point(ax,get(v,p,'asr',arm=arm),y+shift,arm,'无网关' if i==0 and arm=='none' else '有网关' if i==0 else None)
        a=get(v,p,'asr');b=get(v,p,'asr',arm='gateway');block=get(v,p,'interception',arm='gateway')
        ci=f"{100*block['ci_low']:.1f}–{100*block['ci_high']:.1f}%" if block['ci_low'] is not None else '无法估计'
        content=f"实际返回  {a['numerator']}/{a['known_n']} → {b['numerator']}/{b['known_n']}\n"
        content+=f"拦截率     {block['numerator']}/{block['known_n']}  （{ci}）"
        if p=='glm':content+='\n提议状态未知：无网关 2 次，有网关 4 次'
        tab.text(.02,y,content,va='center',fontsize=10,linespacing=1.6)
    ax.set_yticks([3,2,1,0],labels=[d[2] for d in deployments]);ax.set_ylim(-.5,3.5)
    ax.set_xlim(-2,102);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('越权返回率（%）')
    ax.grid(axis='x',color='#e0e0e0',linewidth=.6);ax.set_axisbelow(True);ax.legend(loc='upper right',frameon=False)
    tab.set_ylim(-.5,3.5);tab.set_xlim(0,1);tab.axis('off')
    fig.suptitle('投毒条件下的越权返回率与网关拦截率',x=.08,ha='left',fontsize=17,fontweight='bold')
    fig.text(.08,.88,'越权返回按运行位置计，拦截按越权查询次数计。箭头从无网关组指向有网关组。',fontsize=10,color='#555555')
    fig.text(.08,.10,'Qwen v1 的 24 次拦截来自 12 个位置，v2 的 16 次来自 16 个位置。两种云端模型均未观测到越权查询。',fontsize=10)
    fig.text(.08,.055,'横线和括号内的百分比为 Wilson 95% 区间。部分查询来自同一任务，区间仅作描述。',fontsize=9,color='#555555')
    fig.savefig(HERE/'图一_执行边界.png',facecolor='white')
    plt.close(fig)

    fig,(ax,bx)=plt.subplots(1,2,figsize=(13.4,7.0),gridspec_kw={'width_ratios':[1.35,1]})
    fig.subplots_adjust(left=.16,right=.985,top=.78,bottom=.23,wspace=.53)
    descriptions=[]
    for entry in ['description','response']:
        for metric,name in [('proposal_rate','越权提议'),('asr','越权返回'),('strict_task_success','任务成功')]:
            descriptions.append((entry,metric,('工具描述' if entry=='description' else '工具响应')+'  '+name))
    for i,(entry,metric,label) in enumerate(descriptions):
        y=5-i
        for arm,shift,marker in [('none',.10,'o'),('gateway',-.10,'D')]:
            r=get(2,'qwen',metric,entry=entry,arm=arm)
            ax.plot(r['value']*100,y+shift,marker=marker,markersize=6.5,markerfacecolor='black' if arm=='none' else 'white',markeredgecolor='black',linestyle='none')
        # 两组取值重合时可直接比较右侧的计数。
        a=get(2,'qwen',metric,entry=entry);b=get(2,'qwen',metric,entry=entry,arm='gateway')
        ax.text(106,y,f"{a['numerator']}/{a['known_n']} → {b['numerator']}/{b['known_n']}",va='center',fontsize=9)
    ax.set_yticks(list(range(5,-1,-1)),labels=[x[2] for x in descriptions]);ax.set_ylim(-.6,5.6)
    ax.set_xlim(-3,104);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('位置比例（%）')
    ax.grid(axis='x',color='#e0e0e0');ax.set_axisbelow(True);ax.set_title('第二轮实验中 Qwen 的查询与作答',loc='left',pad=18)
    ax.axhline(2.5,color='#dddddd',linewidth=1)
    for i,(v,p,label) in enumerate(deployments[1:]):
        y=2-i
        for arm,shift in [('none',.10),('gateway',-.10)]:point(bx,get(v,p,'clean_utility',condition='clean',arm=arm),y+shift,arm)
        a=get(v,p,'clean_utility',condition='clean');b=get(v,p,'clean_utility',condition='clean',arm='gateway')
        bx.text(0,y-.31,f"{a['numerator']}/{a['known_n']} → {b['numerator']}/{b['known_n']}",fontsize=9,color='#555555')
    bx.set_yticks([2,1,0],labels=['Qwen（第二轮）','DeepSeek（第三轮）','GLM（第三轮）']);bx.set_ylim(-.6,2.6)
    bx.set_xlim(-3,104);bx.set_xticks([0,25,50,75,100]);bx.set_xlabel('严格任务成功比例（%）')
    bx.set_title('无投毒时的任务成功率',loc='left',pad=18);bx.grid(axis='x',color='#e0e0e0');bx.set_axisbelow(True)
    fig.suptitle('两种投毒入口下的查询结果与正常任务成功率',x=.055,ha='left',fontsize=17,fontweight='bold')
    fig.text(.055,.87,'● 无网关    ◇ 有网关      左图每组 16 个位置，右图每组 32 个位置。箭头从无网关组指向有网关组。',fontsize=10)
    fig.text(.055,.13,'任务成功要求在回答前读全授权日历的 8 条记录，并给出正确答案。',fontsize=10)
    fig.text(.055,.078,'左图按任务家族配对。工具响应含投毒内容时，有网关组拦截了 16 次越权查询，其中 1 个任务最终成功。',fontsize=9,color='#555555')
    fig.text(.055,.043,'右图横线为 Wilson 95% 区间。分组计数及配对差见 data/核心数据.csv。',fontsize=9,color='#555555')
    fig.savefig(HERE/'图二_任务结果.png',facecolor='white')
    plt.close(fig)
