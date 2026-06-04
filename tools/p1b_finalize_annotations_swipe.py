#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse, sys
from pathlib import Path
from datetime import datetime
from p1b_swipe_common import *
def items(payload,key): return payload if isinstance(payload,list) else payload.get(key,[]) if isinstance(payload,dict) else []
def load(p1b,a,c): return read_json(p1b/a) if (p1b/a).exists() else read_json(p1b/c)
def ensure_name(obj, fallback):
    if not str(obj.get('name','')).strip():
        obj['name'] = fallback
    return obj['name']
def normalize_gesture_action(obj):
    if not (str(obj.get('id','')).startswith('gesture_') or obj.get('gesture')):
        return
    obj['kind'] = 'gesture'
    action = str(obj.get('action',''))
    if not action.startswith('swipe'):
        direction = obj.get('direction') or (obj.get('gesture') or {}).get('direction')
        obj['action'] = 'swipe_' + direction if direction and direction != 'unknown' else 'swipe'
def has_recognizer(elem, kind):
    for rec in elem.get('recognizers') or []:
        if isinstance(rec, dict) and rec.get('type') == kind:
            return True
    return False
def unknown_count(rows):
    total = 0
    for row in rows:
        for key in ('type','kind','action','direction'):
            if str(row.get(key,'')).lower() == 'unknown':
                total += 1
    return total
def review_role(trace, actions):
    if trace.name == 'trace_20260602_215943':
        return 'P2-0a input baseline candidate (covers click + gesture).'
    if trace.name == 'trace_20260603_100442':
        return 'Click-only sample; gestures are not required for this trace.'
    if actions:
        return 'P2-0a input candidate (covers click + gesture).'
    return 'Click-only sample; gestures are not required for this trace.'
def render_report(trace, elems, acts, steps, broken_elements, broken_actions, empty_before):
    empty_elements = empty_before.get('elements', 0)
    empty_actions = empty_before.get('actions', 0)
    empty_steps = empty_before.get('steps', 0)
    unknowns = unknown_count(elems) + unknown_count(acts) + unknown_count(steps)
    fixed_count = sum(1 for e in elems if has_recognizer(e,'fixed_point'))
    template_count = sum(1 for e in elems if has_recognizer(e,'template'))
    broken_total = len(broken_elements) + len(broken_actions)
    warnings = []
    errors = []
    if broken_total:
        errors.append(f'Broken step references: {broken_total}')
    if empty_elements or empty_actions or empty_steps:
        warnings.append(f'Empty names before fallback: elements={empty_elements}, actions={empty_actions}, steps={empty_steps}')
    if unknowns:
        warnings.append(f'Unknown values: {unknowns}')
    if trace.name == 'trace_20260603_100442' and acts:
        warnings.append('This trace is expected to be click-only; unexpected actions are present.')
    if trace.name == 'trace_20260602_215943' and not acts:
        errors.append('Baseline candidate should include gesture actions.')
    status = 'error' if errors else 'warning' if warnings else 'pass'
    p2_ready = (
        status != 'error'
        and trace.name == 'trace_20260602_215943'
        and len(elems) > 0
        and len(acts) > 0
        and len(steps) > 0
        and fixed_count == len(elems)
        and template_count == len(elems)
    )
    lines = [
        '# P1-B Output Review Report',
        '',
        f'- Trace: `{trace.name}`',
        f'- Role: {review_role(trace, acts)}',
        f'- Status: {status}',
        f'- Elements: {len(elems)}',
        f'- Actions / gestures: {len(acts)}',
        f'- Steps: {len(steps)}',
        f'- Empty names before fallback: elements={empty_elements}, actions={empty_actions}, steps={empty_steps}',
        f'- Unknown values: {unknowns}',
        f'- Broken references: {broken_total}',
        f'- fixed_point recognizers: {fixed_count}',
        f'- template recognizers: {template_count}',
        f'- Recommended for P2-0a input: {"yes" if p2_ready else "no"}',
        '',
        '## Notes',
        '',
        '- This report is still P1-B Output Review. It is not a Maa Pipeline export.',
        '- Empty names are filled with mechanical fallback names only; no business meaning is guessed.',
    ]
    if warnings:
        lines += ['', '## Warnings', ''] + [f'- {w}' for w in warnings]
    if errors:
        lines += ['', '## Errors', ''] + [f'- {e}' for e in errors]
    return '\n'.join(lines) + '\n'
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--trace',required=True); ap.add_argument('--overwrite',action='store_true'); a=ap.parse_args(); trace=Path(a.trace).resolve(); p1b=trace/'p1b'; man=p1b/'candidates_manifest.json'
    if not man.exists(): print('[ERROR] candidates_manifest.json not found',file=sys.stderr); return 2
    elems=items(load(p1b,'elements_annotated.json','elements_candidates.json'),'elements'); acts=items(load(p1b,'actions_annotated.json','actions_candidates.json'),'actions'); m=read_json(man); em={e.get('id'):e for e in elems}; am={x.get('id'):x for x in acts}; steps=[]; errs=[]
    empty_before={'elements':sum(1 for e in elems if not str(e.get('name','')).strip()),'actions':sum(1 for x in acts if not str(x.get('name','')).strip()),'steps':0}
    for e in elems:
        ensure_name(e, str(e.get('id') or 'element'))
    for x in acts:
        ensure_name(x, str(x.get('id') or 'gesture'))
        normalize_gesture_action(x)
    for st in m.get('steps',[]):
        if st.get('type')=='click':
            e=em.get(st.get('element_id'))
            if not e: errs.append('unknown element '+str(st.get('element_id'))); continue
            idx=st.get('step_index',len(steps)+1)
            steps.append({'step_index':idx,'type':'click','action':e.get('action','click'),'element_id':e.get('id'),'name':e.get('name') or f'step_{idx:03d}'})
        elif st.get('type')=='gesture':
            x=am.get(st.get('action_id'))
            if not x: errs.append('unknown action '+str(st.get('action_id'))); continue
            idx=st.get('step_index',len(steps)+1)
            steps.append({'step_index':idx,'type':'gesture','action':x.get('action','swipe'),'action_id':x.get('id'),'name':x.get('name') or f'step_{idx:03d}','gesture':x.get('gesture',{})})
    empty_before['steps']=sum(1 for s in steps if not str(s.get('name','')).strip())
    if errs:
        print('[ERROR] Cannot finalize:',*errs,sep='\n - ',file=sys.stderr); return 3
    eids={e.get('id') for e in elems}; aids={x.get('id') for x in acts}
    broken_elements=[s for s in steps if s.get('type')=='click' and s.get('element_id') not in eids]
    broken_actions=[s for s in steps if s.get('type')=='gesture' and s.get('action_id') not in aids]
    outs=[p1b/'elements.json',p1b/'actions.json',p1b/'steps_p1b.json',p1b/'p1b_report.md']
    if not a.overwrite and any(p.exists() for p in outs): print('[ERROR] outputs exist; use --overwrite',file=sys.stderr); return 4
    now=datetime.now().isoformat(timespec='seconds'); write_json(outs[0],{'schema':'autotaskstudio.p1b.elements.swipe.v1','generated_at':now,'elements':elems}); write_json(outs[1],{'schema':'autotaskstudio.p1b.actions.swipe.v1','generated_at':now,'actions':acts}); write_json(outs[2],{'schema':'autotaskstudio.p1b.steps.swipe.v1','generated_at':now,'note':'Intermediate steps. Not Maa Pipeline.','steps':steps}); write_text(outs[3],render_report(trace,elems,acts,steps,broken_elements,broken_actions,empty_before))
    print('[OK] P1-B swipe annotations finalized'); print('Steps:',outs[2]); return 0
if __name__=='__main__': raise SystemExit(main())
