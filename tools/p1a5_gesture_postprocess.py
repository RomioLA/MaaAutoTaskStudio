#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse, sys
from pathlib import Path
from p1b_swipe_common import *
def samewin(a,b):
    return (a.get('window_hwnd') and a.get('window_hwnd')==b.get('window_hwnd')) or ((a.get('window_title') or '')==(b.get('window_title') or ''))
def make_drag(a,b,gid,name=''):
    pa,pb=point(a) or {}, point(b) or {}; di=direction(pa,pb); du=duration_ms(a,b); ds=dist(pa,pb)
    out={'type':'mouse_drag','action':'swipe_'+di if di!='unknown' else 'swipe','gesture_id':gid,'name':name,'source':'p1a5_gesture_postprocess','source_start_index':a.get('index',a.get('_line_no')),'source_end_index':b.get('index',b.get('_line_no')),'source_start_line':a.get('_line_no'),'source_end_line':b.get('_line_no'),'time':a.get('time'),'end_time':b.get('time'),'duration_ms':du,'distance':round(ds) if ds is not None else None,'direction':di,'start_point':pa,'end_point':pb,'start_screen_xy':[pa.get('screen_x'),pa.get('screen_y')] if 'screen_x' in pa else None,'end_screen_xy':[pb.get('screen_x'),pb.get('screen_y')] if 'screen_x' in pb else None,'start_window_xy':[pa.get('window_x'),pa.get('window_y')] if 'window_x' in pa else None,'end_window_xy':[pb.get('window_x'),pb.get('window_y')] if 'window_x' in pb else None,'window_title':a.get('window_title') or b.get('window_title') or '','window_hwnd':a.get('window_hwnd') or b.get('window_hwnd'),'window_rect':a.get('window_rect') or b.get('window_rect'),'pre_screenshot':a.get('pre_screenshot') or a.get('screenshot'),'post_screenshot':b.get('post_screenshot') or b.get('screenshot'),'start_crop':a.get('crop'),'end_crop':b.get('crop'),'start_crop_box_in_window':a.get('crop_box_in_window'),'end_crop_box_in_window':b.get('crop_box_in_window')}
    return {k:v for k,v in out.items() if v is not None}
def auto(events,min_distance,max_seconds):
    gs=[]; i=0
    while i<len(events)-1:
        a,b=events[i],events[i+1]
        pa,pb=point(a),point(b); ds=dist(pa,pb); du=duration_ms(a,b)
        if click(a) and click(b) and samewin(a,b) and ds is not None and ds>=min_distance and (du is None or du<=max_seconds*1000):
            gs.append({'id':f'gesture_{len(gs)+1:03d}','name':'','start_event_index':a.get('index',i+1),'end_event_index':b.get('index',i+2),'source_start_line':a.get('_line_no'),'source_end_line':b.get('_line_no'),'distance':round(ds),'duration_ms':du,'direction':direction(pa,pb),'auto_detected':True}); i+=2
        else: i+=1
    return gs
def apply(events,gestures):
    byidx={e.get('index'):e for e in events if isinstance(e.get('index'),int)}; byline={e.get('_line_no'):e for e in events if isinstance(e.get('_line_no'),int)}
    starts={}; consumed=set()
    for n,g in enumerate(gestures,1):
        a=byline.get(g.get('source_start_line')) or byidx.get(g.get('start_event_index')); b=byline.get(g.get('source_end_line')) or byidx.get(g.get('end_event_index'))
        if not a or not b: continue
        al,bl=a.get('_line_no'),b.get('_line_no')
        d=make_drag(a,b,str(g.get('id') or f'gesture_{n:03d}'),str(g.get('name') or '')); d['manual_or_auto']='auto' if g.get('auto_detected') else 'manual'
        starts[al]=d; consumed.update([al,bl])
    out=[]
    for e in events:
        l=e.get('_line_no')
        if l in starts: out.append(starts[l])
        elif l in consumed: continue
        else:
            c=dict(e); c.setdefault('source','original'); out.append(c)
    for i,e in enumerate(out,1): e['p1a5_index']=i
    return out
def review(trace,gestures,events_by_index):
    cards=[]
    for g in gestures:
        a=events_by_index.get(g.get('start_event_index')); b=events_by_index.get(g.get('end_event_index'))
        sc=a.get('crop') if a else None; ec=b.get('crop') if b else None
        cards.append(f"<section class='card'><h2>{esc(g.get('id'))} / {esc(g.get('direction'))}</h2><p>start={esc(g.get('start_event_index'))} end={esc(g.get('end_event_index'))} distance={esc(g.get('distance'))} duration_ms={esc(g.get('duration_ms'))}</p><div class='imgs'><div>{'<img src=../'+esc(sc)+'>' if sc else 'no start crop'}<p>start crop</p></div><div>{'<img src=../'+esc(ec)+'>' if ec else 'no end crop'}<p>end crop</p></div></div></section>")
    return """<!doctype html><meta charset='utf-8'><style>body{font-family:system-ui;margin:24px}.card{border:1px solid #ddd;border-radius:10px;padding:14px;margin:16px 0}.imgs{display:flex;gap:24px}img{max-width:220px;max-height:180px;border:1px solid #aaa}</style><h1>P1-A.5 Gesture Review: %s</h1><p>确认这里的 swipe 是否正确；如果误判，不要继续，重新录制或改 manual json。</p><p>Detected gestures: %d</p>%s"""%(esc(trace.name),len(gestures),''.join(cards) or '<p>No gesture detected.</p>')
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--trace',required=True); ap.add_argument('--auto',action='store_true'); ap.add_argument('--min-distance',type=int,default=80); ap.add_argument('--max-seconds',type=float,default=5); ap.add_argument('--overwrite',action='store_true')
    a=ap.parse_args(); trace=Path(a.trace).resolve(); src=trace/'events.jsonl'
    if not src.exists(): print('[ERROR] events.jsonl not found',src,file=sys.stderr); return 2
    outdir=trace/'p1a5'; outdir.mkdir(exist_ok=True)
    outs=[outdir/'events_p1a5.jsonl',outdir/'gestures_detected.json',outdir/'gestures_manual.template.json',outdir/'gesture_review.html']
    if not a.overwrite and any(p.exists() for p in outs): print('[ERROR] outputs exist; use --overwrite',file=sys.stderr); return 3
    events=read_jsonl(src); gs=auto(events,a.min_distance,a.max_seconds) if a.auto else []
    write_jsonl(outs[0],apply(events,gs)); write_json(outs[1],{'schema':'autotaskstudio.p1a5.gestures_detected.v1','gestures':gs}); write_json(outs[2],{'schema':'autotaskstudio.p1a5.gestures_manual.v1','gestures':[{'id':g.get('id'),'name':g.get('name',''),'start_event_index':g.get('start_event_index'),'end_event_index':g.get('end_event_index')} for g in gs]}); write_text(outs[3],review(trace,gs,{e.get('index'):e for e in events if isinstance(e.get('index'),int)}))
    print('[OK] P1-A.5 gesture postprocess completed'); print('Trace:',trace); print('Gestures:',len(gs)); print('Processed events:',outs[0]); print('Gesture review:',outs[3]); return 0
if __name__=='__main__': raise SystemExit(main())
