#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from datetime import datetime
from p1b_swipe_common import *
def choose(trace,explicit):
    if explicit: return (trace/explicit).resolve()
    p=trace/'p1a5'/'events_p1a5.jsonl'
    return p if p.exists() else trace/'events.jsonl'
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--trace',required=True); ap.add_argument('--events'); ap.add_argument('--overwrite',action='store_true'); a=ap.parse_args(); trace=Path(a.trace).resolve(); src=choose(trace,a.events)
    if not src.exists(): print('[ERROR] event source not found',src,file=sys.stderr); return 2
    out=trace/'p1b'; out.mkdir(exist_ok=True); paths=[out/'elements_candidates.json',out/'actions_candidates.json',out/'candidates_manifest.json',out/'review.html',out/'p1b_report.md']
    if not a.overwrite and any(p.exists() for p in paths): print('[ERROR] outputs exist; use --overwrite',file=sys.stderr); return 3
    events=read_jsonl(src); elements=[]; actions=[]; steps=[]; warns=[]; ec=gc=0
    for si,ev in enumerate(events,1):
        if drag(ev):
            gc+=1; aid=str(ev.get('gesture_id') or f'gesture_{gc:03d}')
            act={'id':aid,'name':ev.get('name',''),'kind':'gesture','action':ev.get('action','swipe'),'source_event_index':si,'source_start_index':ev.get('source_start_index'),'source_end_index':ev.get('source_end_index'),'direction':ev.get('direction','unknown'),'duration_ms':ev.get('duration_ms'),'distance':ev.get('distance'),'start_point':ev.get('start_point',{}),'end_point':ev.get('end_point',{}),'start_crop':ev.get('start_crop'),'end_crop':ev.get('end_crop'),'pre_screenshot':ev.get('pre_screenshot'),'post_screenshot':ev.get('post_screenshot'),'gesture':{'type':'swipe','direction':ev.get('direction','unknown'),'start_point':ev.get('start_point',{}),'end_point':ev.get('end_point',{}),'duration_ms':ev.get('duration_ms'),'distance':ev.get('distance')},'annotation_note':'这是滑动/拖拽动作，不是按钮元素。请人工确认 name/action/direction。'}
            actions.append(act); steps.append({'step_index':len(steps)+1,'type':'gesture','action_id':aid}); continue
        if click(ev):
            ec+=1; p=point(ev); crop=resolve(trace,ev.get('crop')); shot=resolve(trace,ev.get('post_screenshot') or ev.get('screenshot') or ev.get('pre_screenshot')); eid=f'element_{ec:03d}'; roi=roi_from(p,crop); rec=[]
            if crop: rec.append({'type':'template','image':relpath(crop,trace),'threshold':0.82,'roi':roi})
            else: warns.append(f'{eid}: no crop image found')
            fixed={'type':'fixed_point','coordinate':'unknown'}
            if p and 'window_x' in p: fixed={'type':'fixed_point','coordinate':'window','x':p['window_x'],'y':p['window_y']}
            elif p and 'screen_x' in p: fixed={'type':'fixed_point','coordinate':'screen','x':p['screen_x'],'y':p['screen_y']}
            rec.append(fixed); elements.append({'id':eid,'name':'','kind':'button','action':'click','source_event_index':si,'crop':relpath(crop,trace),'screenshot':relpath(shot,trace),'roi':roi,'point':p or {},'window_title':ev.get('window_title',''),'recognizers':rec,'annotation_note':'请人工改 id/name/kind/action/roi。'}); steps.append({'step_index':len(steps)+1,'type':'click','element_id':eid})
    write_json(paths[0],{'schema':'autotaskstudio.p1b.elements_candidates.swipe.v1','elements':elements}); write_json(paths[1],{'schema':'autotaskstudio.p1b.actions_candidates.swipe.v1','actions':actions}); write_json(paths[2],{'schema':'autotaskstudio.p1b.candidates_manifest.swipe.v1','generated_at':datetime.now().isoformat(timespec='seconds'),'event_source':relpath(src,trace),'steps':steps,'warnings':warns})
    # html
    em={e['id']:e for e in elements}; am={x['id']:x for x in actions}; cards=[]
    for st in steps:
        if st['type']=='gesture':
            x=am[st['action_id']]; sc=x.get('start_crop'); ecrop=x.get('end_crop'); cards.append(f"<section class='card gesture'><h2>Step {st['step_index']}: {esc(x['id'])}</h2><p><b>name:</b> {esc(x.get('name')) or '<span class=todo>待填写</span>'}</p><p><b>kind/action:</b> gesture / {esc(x.get('action'))}</p><p><b>direction:</b> {esc(x.get('direction'))} <b>distance:</b> {esc(x.get('distance'))} <b>duration_ms:</b> {esc(x.get('duration_ms'))}</p><p><b>start:</b> <code>{esc(json.dumps(x.get('start_point',{}),ensure_ascii=False))}</code></p><p><b>end:</b> <code>{esc(json.dumps(x.get('end_point',{}),ensure_ascii=False))}</code></p><div class=imgs><div>{'<img src=../'+esc(sc)+'>' if sc else 'no start crop'}<p>start crop</p></div><div>{'<img src=../'+esc(ecrop)+'>' if ecrop else 'no end crop'}<p>end crop</p></div></div></section>")
        else:
            e=em[st['element_id']]; cr=e.get('crop'); cards.append(f"<section class='card'><div>{'<img src=../'+esc(cr)+'>' if cr else 'no crop'}</div><div><h2>Step {st['step_index']}: {esc(e['id'])}</h2><p><b>name:</b> {esc(e.get('name')) or '<span class=todo>待填写</span>'}</p><p><b>kind/action:</b> {esc(e.get('kind'))} / {esc(e.get('action'))}</p><p><b>point:</b> <code>{esc(json.dumps(e.get('point',{}),ensure_ascii=False))}</code></p><p><b>roi:</b> <code>{esc(json.dumps(e.get('roi',[]),ensure_ascii=False))}</code></p></div></section>")
    html="""<!doctype html><meta charset='utf-8'><style>body{font-family:system-ui;margin:24px}.card{border:1px solid #ddd;border-radius:10px;padding:14px;margin:16px 0;display:flex;gap:24px}.gesture{display:block}.imgs{display:flex;gap:24px}img{max-width:220px;max-height:180px;border:1px solid #aaa}.todo{color:#b06b00}</style><h1>P1-B Swipe Review: %s</h1><p>Event source: %s</p><p>Elements: %d / Gestures: %d</p><p>请复制 elements_candidates.json 为 elements_annotated.json；如有手势，也复制 actions_candidates.json 为 actions_annotated.json。</p>%s"""%(esc(trace.name),esc(relpath(src,trace)),len(elements),len(actions),''.join(cards))
    write_text(paths[3],html); write_text(paths[4],f"# P1-B Swipe Report\n\n- Event source: `{relpath(src,trace)}`\n- Elements: {len(elements)}\n- Gestures: {len(actions)}\n")
    print('[OK] P1-B swipe candidates generated'); print('Event source:',src); print('Elements:',paths[0]); print('Actions:',paths[1]); print('Review HTML:',paths[3]); return 0
if __name__=='__main__': raise SystemExit(main())
