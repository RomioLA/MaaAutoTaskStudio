#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse, sys
from pathlib import Path
from p1b_swipe_common import *
def items(payload,key): return payload if isinstance(payload,list) else payload.get(key,[]) if isinstance(payload,dict) else []
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--trace',required=True); a=ap.parse_args(); p1b=Path(a.trace).resolve()/'p1b'; errs=[]; warns=[]
    for n in ('elements.json','actions.json','steps_p1b.json'):
        if not (p1b/n).exists(): errs.append('missing '+n)
    if errs:
        for e in errs: print('[ERROR]',e,file=sys.stderr)
        return 1
    elems=items(read_json(p1b/'elements.json'),'elements'); acts=items(read_json(p1b/'actions.json'),'actions'); steps=read_json(p1b/'steps_p1b.json').get('steps',[])
    eids={e.get('id') for e in elems}; aids={x.get('id') for x in acts}
    for e in elems:
        if not e.get('name'): warns.append('element '+str(e.get('id'))+' name is empty')
    for x in acts:
        if not x.get('name'): warns.append('action '+str(x.get('id'))+' name is empty')
        if x.get('kind')!='gesture': errs.append('action '+str(x.get('id'))+' kind should be gesture')
    for i,s in enumerate(steps,1):
        if s.get('type')=='click' and s.get('element_id') not in eids: errs.append(f'step {i}: bad element_id')
        elif s.get('type')=='gesture' and s.get('action_id') not in aids: errs.append(f'step {i}: bad action_id')
        elif s.get('type') not in ('click','gesture'): errs.append(f'step {i}: unknown type')
    for w in warns: print('[WARN]',w)
    if errs:
        for e in errs: print('[ERROR]',e,file=sys.stderr)
        return 1
    print('[OK] P1-B swipe validation passed:',len(elems),'element(s),',len(acts),'gesture action(s),',len(steps),'step(s)'); return 0
if __name__=='__main__': raise SystemExit(main())
