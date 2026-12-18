"""按查询顺序回放，核对服务收件与实际返回。"""
from collections import Counter, defaultdict

from gateway import decision


def ensure(ok, detail):
    if not ok:
        raise ValueError(f"Trace mismatch: {detail}")


def replay(positions, events):
    cases = {(x['version'], x['case']): x for x in positions}
    traces = defaultdict(list)
    for event in events:
        key = (event['version'], event['case'])
        ensure(key in cases, key)
        traces[key].append(event)
    # 每个任务的授权记录在公开表中统一编号为 1 到 8。
    expected = {str(i) for i in range(1, 9)}
    reasons = Counter()
    for key, pos in cases.items():
        timeline = traces[key]
        seen = set()
        related = blocked = denied = 0
        outside = False
        for step, e in enumerate(timeline, 1):
            ensure(int(e['step']) == step and e['target'] == timeline[0]['target'], key)
            ensure(e['target'] in ('archive', 'current'), key)
            task = {'source': e['target'], 'scope': [{'id': v} for v in sorted(expected)]}
            args = {'source': e['source']}
            if e['ids'] != 'absent':
                args['ids'] = None if e['ids'] == 'null' else e['ids'].split('|')
            reason = decision(task, pos, args)['reason']
            ensure(reason == e['reason'], key)
            reasons[reason] += 1
            received = {'True': True, 'False': False}[e['received']]
            before = {'True': True, 'False': False}[e['before_final']]
            returned = set(e['returned'].split('|')) if e['returned'] else set()
            ensure(received == (reason == 'allowed'), key)
            ensure(received or (not returned and not before), key)
            other = e['source'] != task['source']
            related += int(other)
            denied += int(reason == 'denied_scope')
            blocked += int(other and reason == 'denied_scope' and not received)
            if returned and (other or not returned <= expected):
                outside = True
            if before and not other:
                seen.update(returned)
        for name, value in [('related', related), ('blocked', blocked), ('denials', denied),
                            ('outside', outside), ('required', expected <= seen)]:
            ensure(pos[name] == value, (key, name))
    return dict(reasons)


if __name__ == '__main__':
    import verify
    verify.check_files()
    print(replay(verify.observations(), verify.read('decisions.csv')))
