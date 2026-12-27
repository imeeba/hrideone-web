"""cmp.py name [width...] -> differences staging vs live baseline, matched by text"""
import sys, json, re, collections
name=sys.argv[1]; widths=sys.argv[2:] or ['1440','768','390']
import os; SD=os.environ.get('S','stg'); L=json.load(open(f'live/{name}.json')); S=json.load(open(f'{SD}/{name}.json'))
def key(t): return re.sub(r'[\s\u200b]+','',t)[:50]
def rgb(c):
    m=re.findall(r'[\d.]+',c); return tuple(round(float(x)) for x in m[:3])+((round(float(m[3]),2),) if len(m)>3 else ())
def cdiff(a,b):
    a,b=rgb(a),rgb(b); return len(a)!=len(b) or max(abs(x-y) for x,y in zip(a,b))>3
tot=collections.Counter()
for w in widths:
    Z=os.environ.get('Z','main'); l=[i for i in L[w]['items'] if i['z']==Z]; s=[i for i in S[w]['items'] if i['z']==Z]
    print(f'\n== {name} @{w}  height live {L[w]["H"]} stg {S[w]["H"]} (d {S[w]["H"]-L[w]["H"]})  items live {len(l)} stg {len(s)}')
    idx=collections.defaultdict(list)
    for i in s: idx[(i['k'],key(i['t']))].append(i)
    used=collections.Counter(); prev=None; miss=[]
    for a in l:
        k=(a['k'],key(a['t'])); c=idx.get(k)
        if not c or used[k]>=len(c): miss.append(a); continue
        c2=[x for x in c if not x.get('_u')]; b=min(c2,key=lambda x:abs(x['y']-a['y'])); b['_u']=1; used[k]+=1; d=[]
        if a['k']=='txt':
            if abs(a['fs']-b['fs'])>0.6: d.append(f"size {a['fs']}→{b['fs']}")
            if a['fw']!=b['fw']: d.append(f"weight {a['fw']}→{b['fw']}")
            if a['ff'].lower()!=b['ff'].lower(): d.append(f"font {a['ff']}→{b['ff']}")
            if a['lh']!=b['lh'] and not (isinstance(a['lh'],float) and isinstance(b['lh'],float) and abs(a['lh']-b['lh'])<=1): d.append(f"lh {a['lh']}→{b['lh']}")
            if cdiff(a['col'],b['col']): d.append(f"color {a['col']}→{b['col']}")
            if a['ls']!=b['ls'] and abs(float(re.sub(r'[^-\d.]','',a['ls']) or 0)-float(re.sub(r'[^-\d.]','',b['ls']) or 0))>0.15: d.append(f"ls {a['ls']}→{b['ls']}")
            if a['ta']!=b['ta'] and {a['ta'],b['ta']}!={'start','left'}: d.append(f"align {a['ta']}→{b['ta']}")
            if a['tt']!=b['tt']: d.append(f"case {a['tt']}→{b['tt']}")
            if a.get('bg')!=b.get('bg') and not (a.get('bg','')[:3]==b.get('bg','')[:3]=='rgb' and not cdiff(a['bg'],b['bg'])): d.append(f"bg {a.get('bg')}→{b.get('bg')}")
            elif a.get('rad')!=b.get('rad') and a.get('d',9)<3: d.append(f"radius {a.get('rad')}→{b.get('rad')}")
            elif a.get('pad')!=b.get('pad') and a.get('d',9)==0 and b.get('d',9)==0: d.append(f"pad {a.get('pad')}→{b.get('pad')}")
        else:
            if abs(a['w']-b['w'])>4 or abs(a['h']-b['h'])>4: d.append(f"img {a['w']}x{a['h']}→{b['w']}x{b['h']}")
            if a['rad']!=b['rad']: d.append(f"radius {a['rad']}→{b['rad']}")
        if abs(a['x']-b['x'])>4: d.append(f"x {a['x']}→{b['x']}")
        if a['k']=='txt' and abs(a['w']-b['w'])>8: d.append(f"w {a['w']}→{b['w']}")
        if prev:
            ga=a['y']-prev[0]['y']; gb=b['y']-prev[1]['y']
            if abs(ga-gb)>6: d.append(f"gap-from-prev {ga}→{gb}")
        prev=(a,b)
        for x in d: tot[x.split(' ')[0]]+=1
        if d: print(f"  y{a['y']:>5} <{a.get('tag','img')}> {a['t'][:38]!r}: "+'; '.join(d))
    extra=[b for k,c in idx.items() for b in c if not b.get('_u')]
    if miss: print('  ONLY LIVE:',[m['t'][:30] for m in miss][:25], len(miss))
    if extra: print('  ONLY STG :',[m['t'][:30] for m in extra][:25], len(extra))
print('\nTOTAL',dict(tot))
