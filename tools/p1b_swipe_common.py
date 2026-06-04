#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import json, math, os, re, html, struct
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple
IMAGE_EXTS={'.png','.jpg','.jpeg','.bmp','.webp'}
def read_jsonl(path:Path)->List[Dict[str,Any]]:
    rows=[]
    with path.open('r',encoding='utf-8-sig') as f:
        for i,line in enumerate(f,1):
            s=line.strip()
            if not s: continue
            o=json.loads(s)
            if isinstance(o,dict): o.setdefault('_line_no',i); rows.append(o)
    return rows
def write_jsonl(path:Path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='\n') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
def read_json(path:Path):
    with path.open('r',encoding='utf-8-sig') as f: return json.load(f)
def write_json(path:Path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='\n') as f: json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n')
def write_text(path:Path,text:str): path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text,encoding='utf-8',newline='\n')
def esc(x): return html.escape('' if x is None else str(x),quote=True)
def nkey(s): return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)',s)]
def list_images(folder:Path):
    return sorted([p for p in folder.rglob('*') if p.is_file() and p.suffix.lower() in IMAGE_EXTS], key=lambda p:nkey(str(p))) if folder.exists() else []
def relpath(path,start):
    if not path: return None
    try: return path.resolve().relative_to(start.resolve()).as_posix()
    except Exception: return os.path.relpath(path,start).replace('\\','/')
def pair(obj,keys):
    for k in keys:
        v=obj.get(k)
        if isinstance(v,(list,tuple)) and len(v)>=2 and isinstance(v[0],(int,float)) and isinstance(v[1],(int,float)): return float(v[0]),float(v[1])
    return None
def num(obj,keys):
    for k in keys:
        v=obj.get(k)
        if isinstance(v,(int,float)): return float(v)
    return None
def nested(obj,paths):
    for a,b in paths:
        c=obj.get(a)
        if isinstance(c,dict) and isinstance(c.get(b),(int,float)): return float(c[b])
    return None
def window_rect(ev):
    r=ev.get('window_rect') or ev.get('rect')
    if isinstance(r,(list,tuple)) and len(r)>=4 and all(isinstance(x,(int,float)) for x in r[:4]):
        l,t,c,d=map(int,r[:4])
        return (l,t,c-l,d-t) if c>l and d>t else (l,t,c,d)
    if isinstance(r,dict):
        l=r.get('left',r.get('x')); t=r.get('top',r.get('y')); w=r.get('width',r.get('w')); h=r.get('height',r.get('h'))
        if w is None and 'right' in r and l is not None: w=r['right']-l
        if h is None and 'bottom' in r and t is not None: h=r['bottom']-t
        if all(isinstance(x,(int,float)) for x in (l,t,w,h)): return int(l),int(t),int(w),int(h)
    return None
def point(ev):
    wp=pair(ev,('window_relative_xy','window_xy','client_xy','relative_xy','rel_xy','local_xy','window_pos','client_pos'))
    sp=pair(ev,('screen_xy','global_xy','abs_xy','screen_pos','global_pos','mouse_xy','click_xy','xy','pos','position'))
    wx=wp[0] if wp else num(ev,('window_x','client_x','relative_x','rel_x','local_x'))
    wy=wp[1] if wp else num(ev,('window_y','client_y','relative_y','rel_y','local_y'))
    sx=sp[0] if sp else num(ev,('screen_x','global_x','abs_x','x'))
    sy=sp[1] if sp else num(ev,('screen_y','global_y','abs_y','y'))
    if wx is None: wx=nested(ev,(('window_point','x'),('client_point','x'),('relative_point','x')))
    if wy is None: wy=nested(ev,(('window_point','y'),('client_point','y'),('relative_point','y')))
    if sx is None: sx=nested(ev,(('screen_point','x'),('point','x'),('mouse','x')))
    if sy is None: sy=nested(ev,(('screen_point','y'),('point','y'),('mouse','y')))
    rect=window_rect(ev)
    if (wx is None or wy is None) and sx is not None and sy is not None and rect:
        l,t,_,_=rect; wx=sx-l; wy=sy-t
    if wx is None and sx is None: return None
    if wy is None and sy is None: return None
    out={}
    if sx is not None and sy is not None: out.update(screen_x=round(sx),screen_y=round(sy))
    if wx is not None and wy is not None: out.update(window_x=round(wx),window_y=round(wy))
    return {k:int(v) for k,v in out.items()}
def click(ev):
    s=' '.join(str(ev.get(k,'')) for k in ('type','event','event_type','kind','action','name')).lower()
    return not any(w in s for w in ('drag','swipe')) and (any(w in s for w in ('click','tap','mouse_down','mouse_up')) or point(ev) is not None)
def drag(ev):
    s=' '.join(str(ev.get(k,'')) for k in ('type','event','event_type','kind','action','name')).lower(); return any(w in s for w in ('drag','swipe'))
def dt(ev):
    try: return datetime.fromisoformat(ev.get('time'))
    except Exception: return None
def duration_ms(a,b):
    da,db=dt(a),dt(b)
    return int((db-da).total_seconds()*1000) if da and db else None
def dist(a,b):
    if a and b and all(k in a and k in b for k in ('window_x','window_y')): return math.hypot(b['window_x']-a['window_x'],b['window_y']-a['window_y'])
    if a and b and all(k in a and k in b for k in ('screen_x','screen_y')): return math.hypot(b['screen_x']-a['screen_x'],b['screen_y']-a['screen_y'])
    return None
def direction(a,b):
    if not a or not b: return 'unknown'
    if all(k in a and k in b for k in ('window_x','window_y')): dx=b['window_x']-a['window_x']; dy=b['window_y']-a['window_y']
    elif all(k in a and k in b for k in ('screen_x','screen_y')): dx=b['screen_x']-a['screen_x']; dy=b['screen_y']-a['screen_y']
    else: return 'unknown'
    return ('right' if dx>0 else 'left') if abs(dx)>=abs(dy) else ('down' if dy>0 else 'up')
def resolve(trace,value):
    if not value: return None
    p=Path(value)
    if p.is_absolute(): return p if p.exists() else None
    c=trace/p
    if c.exists(): return c
    for f in ('crops','screenshots','images'):
        c=trace/f/value
        if c.exists(): return c
    return None
def image_size(path):
    try:
        with path.open('rb') as f:
            h=f.read(32)
            if h.startswith(b'\x89PNG\r\n\x1a\n'):
                f.seek(16); w,hh=struct.unpack('>II',f.read(8)); return int(w),int(hh)
    except Exception: return None
    return None
def roi_from(p,crop):
    w=h=160
    if crop:
        s=image_size(crop)
        if s: w,h=s
    if p and 'window_x' in p and 'window_y' in p: return [max(0,p['window_x']-w//2),max(0,p['window_y']-h//2),w,h]
    return [0,0,w,h]
