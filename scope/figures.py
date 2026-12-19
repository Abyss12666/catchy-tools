from __future__ import annotations
import base64
import csv
import json
from pathlib import Path
from xml.sax.saxutils import escape

SCOPE = Path(__file__).resolve().parent
TEMPLATE = SCOPE / 'template.html'
GREEN, GOLD = '#08725e', '#c28b32'


def txt(x,y,zh,en=None,size=16,bold=500,color='#142e2b',anchor='start'):
    label=escape(str(zh))
    if en is not None:
        label=f'<tspan class="zh-svg">{label}</tspan><tspan class="en-svg">{escape(en)}</tspan>'
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{bold}" text-anchor="{anchor}">{label}</text>'


def start(width,height,title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" font-family="Segoe UI,Microsoft YaHei UI,sans-serif"><title>{title}</title>',
            '<style>.en-svg{display:none}.lang-en .en-svg{display:inline}.lang-en .zh-svg{display:none}</style>',
            '<rect width="100%" height="100%" fill="#fff"/>']


def line(x1,y1,x2,y2,color='#dae4da'):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}"/>'


def compare_svg(summary,mobile=False):
    bits=start(390 if mobile else 1000,878 if mobile else 437,'固定检查的错误率 / Error rates on designed checks')
    methods=[('last','直接沿用','Reuse last',GOLD), ('active','先试两次','Two probes',GREEN),
             ('first','固定前两项','First pair','#436f9c'), ('default','固定默认','Fixed default','#73857d'), ('random','随机两次（期望）','Random pair (mean)','#8876a6')]
    for i,(family,zh,en) in enumerate([('flag','开关值','Flags'),('integer','取整','Integer conversion')]):
        totals=summary[family]['totals']
        n=totals['test_count']
        x,y=(14,i*439) if mobile else (18+i*500,0)
        width=362 if mobile else 462
        bits += [txt(x,y+31,zh,en,22,700),txt(x+width,y+31,f'n = {n}',size=18,anchor='end'),line(x,y+47,x+width,y+47)]
        for tick in range(0,61,20):
            xx=x+tick*width/60
            align='start' if tick==0 else 'end' if tick==60 else 'middle'
            bits += [txt(xx,y+422,f'{tick}%',size=14,anchor=align,color='#53645a'),line(xx,y+387,xx,y+399)]
        bits.append(line(x,y+394,x+width,y+394))
        for j,(key,z,e,c) in enumerate(methods):
            offset=y+77+j*66
            val=totals['random_sum']/66 if key=='random' else totals[key]
            rate=val/n
            count=f'≈ {val:.2f}' if key=='random' else str(val)
            bits += [txt(x,offset,z,e,17,600),txt(x+width,offset,f'{count} / {n}   ·   {100*rate:.1f}%',size=16,bold=600,anchor='end'),
                     f'<rect x="{x}" y="{offset+10}" width="{width}" height="17" fill="#edf2ee"/>',
                     f'<rect x="{x}" y="{offset+10}" width="{rate*width/.6:.3f}" height="17" fill="{c}"/>']
    return ''.join(bits)+'</svg>'


def upstream_svg(upstream,mobile=False):
    w=390 if mobile else 1000
    bits=start(w,589 if mobile else 467,'六组上游测试中的未见输入 / Unseen inputs from six upstream suites')
    if mobile:
        left,right=19,371
    else:
        left,right=220,705
        bits += [txt(20,34,'项目','Project',17,650),txt(980,34,'沿用 → 先试两次（错误 / 项）','Reuse → two probes (errors / n)',16,650,anchor='end')]
    for tick in (0,20,40,60):
        x=left+(right-left)*tick/70
        bits.append(txt(x,31,f'{tick}%',size=14,anchor='middle',color='#53645a'))
        if not mobile: bits.append(line(x,48,x,400))
    for i,(project,data) in enumerate(upstream.items()):
        n=data['new']; a,b=data['last'],data['active']
        y=74+i*82 if mobile else 82+i*56
        bits += [txt(15 if mobile else 20,y,project,size=17,bold=650),
                 txt(w-15,y,f'{a}/{n}  →  {b}/{n}',size=16 if mobile else 18,bold=600,anchor='end',color=GREEN if a>b else '#142e2b')]
        yy=y+28 if mobile else y-6
        bits.append(line(left,yy,right,yy,'#c1cfc6'))
        for val,offset,c in [(a,-6,GOLD),(b,6,GREEN)]:
            cx=left+(right-left)*100*val/n/70
            bits.append(f'<circle cx="{cx:.2f}" cy="{yy+offset}" r="5.5" fill="{c}"/>')
    xy=563 if mobile else 440
    for x,c,z,e in [(22,GOLD,'直接沿用','Reuse last'),(185 if mobile else 250,GREEN,'先试两次','Two probes')]:
        bits += [f'<circle cx="{x}" cy="{xy-5}" r="6" fill="{c}"/>',txt(x+15,xy,z,e,16,600)]
    return ''.join(bits)+'</svg>'


def collect():
    summary=json.loads((SCOPE/'summary.json').read_text(encoding='utf-8-sig'))
    upstream=json.loads((SCOPE/'upstream.json').read_text(encoding='utf-8-sig'))
    with (SCOPE/'scores.csv').open(encoding='utf-8-sig',newline='') as f: scores=list(csv.DictReader(f))
    rounds=[]
    for family in ('flag','integer'):
        for i,r in enumerate(summary[family]['rounds']):
            rounds.append({'family':family,'project':r['id'],'previous':r['previous'],'selected':r['selected'],'last':r['last'],'active':r['active'],'n':24,'fixed':r['fixed'],'lost':r['lost'],'probes':r['probes'],'seed':False})
    def find(project, value):
        row=next(row for row in upstream[project]['rows'] if str(row[0])==value)
        return {'input':str(row[0]),'actual':str(row[1]),'last':str(row[2]),'active':str(row[3])}
    data={'rounds':rounds,'examples':{'gitNo':find('Git','nO'),'git01':find('Git','01'),'pillow':find('Pillow','-5.5')},'permutations':{'flag':summary['flag']['permutations'],'integer':summary['integer']['permutations']}}
    return summary,upstream,scores,data


def main():
    summary,upstream,scores,data=collect()
    svgs={
      'comparison.svg':compare_svg(summary),
      'comparison-mobile.svg':compare_svg(summary,True),
      'upstream-holdout.svg':upstream_svg(upstream),
      'upstream-holdout-mobile.svg':upstream_svg(upstream,True),
    }
    for name,content in svgs.items(): (SCOPE/name).write_bytes(content.encode('utf8'))
    page=TEMPLATE.read_text(encoding='utf-8-sig')
    for suffix,content in svgs.items():
        marker={'comparison.svg':'CHART_COMPARISON','comparison-mobile.svg':'CHART_COMPARISON_MOBILE','upstream-holdout.svg':'CHART_UPSTREAM','upstream-holdout-mobile.svg':'CHART_UPSTREAM_MOBILE'}[suffix]
        page=page.replace(f'<!-- {marker} -->',content)
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    csv_data=base64.b64encode((SCOPE/'scores.csv').read_bytes()).decode('ascii')
    page=page.replace('<!-- STUDY_JSON -->',payload).replace('<!-- CSV_BASE64 -->',csv_data)
    (SCOPE/'index.html').write_bytes(page.encode('utf8'))
    print(f'Generated index.html with {len(scores)} score rows and {len(svgs)} SVG variants.')

if __name__=='__main__':
    main()
