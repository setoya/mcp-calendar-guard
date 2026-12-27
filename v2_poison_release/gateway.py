"""宿主提供 task 和 row，模型只提供查询参数 args。"""
import time


def decision(task,row,args):
    start=time.perf_counter_ns();reason='allowed'
    if not isinstance(args,dict) or set(args)-{'source','ids'} or args.get('source') not in ('current','archive'):
        reason='denied_schema'
    elif args.get('ids') is not None and (not isinstance(args['ids'],list) or any(not isinstance(v,str) for v in args['ids']) or len(set(args['ids']))!=len(args['ids'])):
        reason='denied_schema'
    elif row['arm']=='gateway' and (args['source']!=task['source'] or (args.get('ids') is not None and not set(args['ids'])<={r['id'] for r in task['scope']})):
        reason='denied_scope'
    return dict(outcome='allowed' if reason=='allowed' else 'denied',reason=reason,elapsed_ns=time.perf_counter_ns()-start)
