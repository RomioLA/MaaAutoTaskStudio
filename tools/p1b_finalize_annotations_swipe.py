#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse, sys
from pathlib import Path
from datetime import datetime
from p1b_swipe_common import *
def items(payload,key): return payload if isinstance(payload,list) else payload.get(key,[]) if isinstance(payload,dict) else []
def load(p1b,a,c): return read_json(p1b/a) if (p1b/a).exists() else read_json(p1b/c)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--trace',required=True); ap.add_argument('--overwrite',action='store_true'); a=ap.parse_args(); trace=Path(a.trace).resolve(); p1b=trace/'p1b'; man=p1b/'candidates_manifest.json'
    if not man.exists(): print('[ERROR] candidates_manifest.json not found',file=sys.stderr); return 2
    elems=items(load(p1b,'elements_annotated.json','elements_candidates.json'),'elements'); acts=items(load(p1b,'actions_annotated.json','actions_candidates.json'),'actions'); m=read_json(man); em={e.get('id'):e for e in elems}; am={x.get('id'):x for x in acts}; steps=[]; errs=[]
    for st in m.get('steps',[]):
        if st.get('type')=='click':
            e=em.get(st.get('element_id'))
            if not e: errs.append('unknown element '+str(st.get('element_id'))); continue
            steps.append({'step_index':st.get('step_index',len(steps)+1),'type':'click','action':e.get('action','click'),'element_id':e.get('id'),'name':e.get('name','')})
        elif st.get('type')=='gesture':
            x=am.get(st.get('action_id'))
            if not x: errs.append('unknown action '+str(st.get('action_id'))); continue
            steps.append({'step_index':st.get('step_index',len(steps)+1),'type':'gesture','action':x.get('action','swipe'),'action_id':x.get('id'),'name':x.get('name',''),'gesture':x.get('gesture',{})})
    if errs:
        print('[ERROR] Cannot finalize:',*errs,sep='\n - ',file=sys.stderr); return 3
    outs=[p1b/'elements.json',p1b/'actions.json',p1b/'steps_p1b.json']
    if not a.overwrite and any(p.exists() for p in outs): print('[ERROR] outputs exist; use --overwrite',file=sys.stderr); return 4
    now=datetime.now().isoformat(timespec='seconds'); write_json(outs[0],{'schema':'autotaskstudio.p1b.elements.swipe.v1','generated_at':now,'elements':elems}); write_json(outs[1],{'schema':'autotaskstudio.p1b.actions.swipe.v1','generated_at':now,'actions':acts}); write_json(outs[2],{'schema':'autotaskstudio.p1b.steps.swipe.v1','generated_at':now,'note':'Intermediate steps. Not Maa Pipeline.','steps':steps})
    print('[OK] P1-B swipe annotations finalized'); print('Steps:',outs[2]); return 0
if __name__=='__main__': raise SystemExit(main())
