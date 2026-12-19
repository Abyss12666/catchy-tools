"""Rebuild the published CSV files and vector figures locally. No plotting packages."""
from pathlib import Path
import subprocess, sys, csv, io, json, hashlib
from html import escape

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'median-witness'), str(ROOT / 'suite-check')]
from witness import inspect_rows
from suite_check import compare


def write(name, text):
    f = ROOT / name
    blob = text.replace('\r\n', '\n').encode('utf8')
    if sys.argv[1:] == ['--check']:
        if blob != f.read_bytes():
            raise SystemExit(f'Difference in {name}')
    else:
        f.write_bytes(blob)


def table(file, header, rows):
    text = io.StringIO()
    out = csv.writer(text, lineterminator='\n')
    out.writerow(header.split())
    out.writerows(rows)
    write('data/' + file + '.csv', text.getvalue())


def gather():
    def node(*args):
        return subprocess.check_output(['node', *args], cwd=ROOT/'receipt-lab', timeout=60).decode('utf8')
    write('data/budget.csv', node('budget.mjs'))
    base = json.loads(node('measure.mjs', '--all'))
    keys = 'n position expected full tail receipts'
    table('replays', keys, ([row[k] for k in keys.split()] for row in base['matrix']))
    text = node('windows.mjs')
    write('data/windows.csv', text)
    grid = {(int(r['n']), int(r['window'])): (int(r['missed']), int(r['bytes']))
            for r in csv.DictReader(io.StringIO(text))}
    pairs = {}
    for known in range(5):
        for bp in range(0, 10001, 500):
            v = inspect_rows([(8, 5)]*known + [None]*(4-known), bp)
            pairs[known, bp] = [str(v[k]) for k in ('prove', 'refute')]
    table('thresholds', 'known bp prove refute', ([*k, *v] for k,v in pairs.items()))
    checks = []
    for n in (5, 6, 7, 9, 13, 16):
        names = [f'case-{i}' for i in range(n)]
        plan = dict(scope='example', source=hashlib.sha256(b'example').hexdigest(), tests=names)
        for i in range(n):
            for edit, ids in [('delete', names[:i]+names[i+1:]), ('replace', names[:i]+['new']+names[i+1:]),
                              ('repeat', names+[names[i]])]:
                try:
                    verdict = compare(plan, dict(plan,tests=[[name,'pass'] for name in ids]))
                    strict = verdict['verdict'] == 'review'
                except ValueError as exc:
                    if str(exc) != 'duplicate test ID' or edit != 'repeat':
                        raise
                    strict = True
                checks.append([n,i,edit,int(len(ids)!=n),int(set(ids)!=set(names)),int(strict)])
    table('checks','n position edit count unique strict',checks)
    return grid, base['stats'], pairs, checks


INK, DARK, RED, DIM, GRID = '#211d1b','#342e27','#B13A19','#635749','#d6cbbc'
N = [8,16,32,64,128]


def english(svg):
    import re
    labels = {
        '(20, 0) 和 (20, 0)': '(20, 0) twice',
        '(8, 5) 和未知': '(8, 5) and a gap',
        '1 对': '1 pair',
        '2 对': '2 pairs',
        '129 种窗口与保全回执的对照': '129 windows vs. keeping receipts',
        '228,176 字节': '228,176 bytes',
        '236,152 字节': '236,152 bytes',
        '992 组合成回放，含 744 组异常。三类异常逐个位置注入。字节为全批 JSON 总量，横条从 0 到 744 组。': '992 synthetic runs, 744 with a fault. Three faults tested at each position. Total JSON bytes. Bars span 0–744 misses.',
        'n 为前序事件数，k 为保留条数。末尾另有两条成功回执。': 'n events precede two successes. Keep the last k events.',
        '丢了两对计时，什么能证明耗时减半？': 'What would prove a 50% cut in median time?',
        '两份名单共同漏项': 'Both omit a test',
        '两对均已补齐': 'Both gaps filled',
        '两条可能的补查结果，分别排序后看中间两项': 'Two possible outcomes. Sort each column and take the middle two.',
        '两轮测试，分别跑了哪两项？': 'Which two tests ran each time?',
        '中位耗时降幅': 'Median cut',
        '保留哪些记录？窗口长度、误放率和字节预算': 'What to keep? Window size, misses and byte budget',
        '保留回执  ·  0': 'Receipts  ·  0',
        '候选耗时，从小到大': 'Candidate, sorted',
        '再改一个字段，把正确的缺席名单配上错误的放行判定': 'Flip one field. Correct list of missing tests, wrong decision to accept.',
        '再查到的计时对': 'Pairs recovered',
        '删掉一项': 'Delete one',
        '原耗时，从小到大': 'Baseline, sorted',
        '原计划 4 对。上图为两种假设，米色底标出中间两项。下图为最有利结果下的补查下界，实际未必够。': 'Four pairs planned. Beige marks the two central ranks. Counts below are best-case bounds. More reads may be needed.',
        '只查缺席名单': 'Names alone',
        '只留末 12 条': 'Last 12 events',
        '只读末 k 条，多少异常会被放过（%）': 'Faults missed with the last k events (%)',
        '可能推翻，至少再查': 'Min. reads to refute',
        '可能证明，至少再查': 'Min. reads to prove',
        '合计 JSON 体积（kB，十进制）': 'Total JSON size (decimal kB)',
        '同时核对名单和裁决': 'Names and verdict',
        '名单长度为 5、6、7、9、13、16。独立基线列使用另存的原名单逐项核对。图 c 复用删除位置。': 'Roster sizes 5, 6, 7, 9, 13, 16. Frozen uses the original roster kept separately. Panel c reuses the deletion positions.',
        '名称集合': 'ID set',
        '回到只知道两对 (8, 5) 的起点，目标从 37.50% 上调一个基点，补查方向就反过来': 'Back to two known (8, 5) pairs. Raising the target by one basis point flips the cheaper verdict.',
        '回执全留，另留末 8 条进度': 'Receipts + last 8 updates',
        '多跑一次': 'Repeat one',
        '实跑名单变化及五种故障下的检出数': 'Two test runs and five ways to break the roster',
        '少 7,976 字节': '7,976 B less',
        '少了 test_total，多了 test_label。': 'Missing test_total. Extra test_label.',
        '换掉一项': 'Swap one',
        '未达 50%': 'Below 50%',
        '未达标': 'Falls short',
        '每种错误各试 56 个位置，拦下了几次？': 'Faults caught at 56 positions per row',
        '每行有 3n 组异常。只要 k &lt; n + 2，最早的异常就可能被截掉。': '3n faults per row. When k &lt; n + 2, the earliest fault can vanish.',
        '测试数量相同，测到的功能变了。': 'Same count, different behavior tested.',
        '独立基线': 'Frozen',
        '相近的存储预算，截断日志和保全回执差多少？': 'What fits in roughly the same number of bytes?',
        '第 1 次   2 / 2 通过': 'Run 1    2 / 2 passed',
        '第 2 次   2 / 2 通过': 'Run 2    2 / 2 passed',
        '第四对任取非负值': 'Any nonnegative last pair',
        '若第三对仍为 (8, 5)': 'Third pair is (8, 5)',
        '计数': 'Count',
        '误放组数': 'Misses',
        '跳过一项': 'Skip one',
        '达到 50%': 'Meets 50%',
        '达标': 'Meets target',
        '逐项核对': 'Full check',
        '降幅门槛': 'Target cut',
    }
    def translate(m):
        v = m[1]
        if v.startswith('k='):
            v = v.removesuffix(' 组')
        v = labels.get(v, v).replace('误放 ', 'Missed ').replace('中位数 ', 'Median ')
        return '>' + v + '<'
    out = re.sub(r'>([^<>]+)<', translate, svg)
    if re.search('[一-鿿]', out):
        raise ValueError('Untranslated caption')
    return out


class Plot:
    def __init__(self, title, height=580):
        self.lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 {height}" width="1160" height="{height}">',
                      f'<title>{escape(title)}</title>', '<rect width="100%" height="100%" fill="white"/>']

    def text(self,x,y,text,size=19,color=INK,align='start',bold=False):
        self.lines.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" font-size="{size}" '
                          f'font-weight="{700 if bold else 400}" fill="{color}" '
                          f'font-family="Arial, Microsoft YaHei, sans-serif">{escape(str(text))}</text>')

    def line(self,x,y,end,b,color=GRID,w=1,dash=''):
        self.lines.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{end:.2f}" y2="{b:.2f}" '
                          f'stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')

    def box(self,x,y,w,h,c):
        self.lines.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')

    def dot(self,x,y,r,c):
        self.lines.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}"/>')

    def panel(self,x,y,label,title):
        self.text(x,y,label,25,INK,bold=True)
        self.text(x+34,y,title,22,INK,bold=True)

    def save(self,name):
        svg = '\n'.join(self.lines+['</svg>',''])
        write('assets/'+name+'.svg', svg)
        write('assets/'+name+'.en.svg', english(svg))


def receipt(grid, stats):
    p = Plot('保留哪些记录？窗口长度、误放率和字节预算',636)
    p.panel(20,36,'a','只读末 k 条，多少异常会被放过（%）')
    p.panel(640,36,'b','129 种窗口与保全回执的对照')
    keys = [2,4,8,16,32,64,128,130]
    p.text(71,87,'n \\ k',17,DIM,'end')
    for j,k in enumerate(keys):
        p.text(115+65*j,87,k,18,RED if k==8 else INK,'middle',k==8)
    for i,n in enumerate(N):
        y=98+48*i
        p.text(67,y+30,n,19,INK,'end')
        for j,k in enumerate(keys):
            ratio=grid[n,k][0]/(3*n)
            color=['#eee7d9','#fee6ce','#fdd0a2','#fdae6b','#ef7545','#d2472b','#a33120','#79211d'][int(7*ratio)]
            p.box(83+65*j,y,63,46,color)
            p.text(115+65*j,y+29,round(ratio*100,1) if 0<ratio<1 else int(ratio*100),17,'white' if ratio>=4/7 else INK,'middle')
    p.text(21,371,'n 为前序事件数，k 为保留条数。末尾另有两条成功回执。',18,DIM)
    p.text(21,402,'每行有 3n 组异常。只要 k < n + 2，最早的异常就可能被截掉。',18,DIM)
    def xy(b,m):return 706+409*b/1500000,337-239*m/744
    for m in [0,186,372,558,744]:
        y=xy(0,m)[1];p.line(706,y,1115,y);p.text(694,y+6,m,17,DIM,'end')
    for b in [0,500000,1000000,1500000]:
        x=xy(b,0)[0];p.line(x,337,x,343,INK);p.text(x,364,int(b/1000),17,DIM,'middle')
    p.text(648,75,'误放组数',17,DIM)
    p.text(1117,398,'合计 JSON 体积（kB，十进制）',17,DIM,'end')
    for k in range(2,131):
        m,b=[sum(grid[n,k][i] for n in N) for i in [0,1]]
        x,y=xy(b,m)
        if k>2:p.line(*last,x,y,RED,2.6)
        last=(x,y)
        if k in [8,32,64,130]:
            p.dot(x,y,5,RED);p.text(x+(10 if k!=130 else -10),y-(8 if k!=130 else 52),f'k={k}   {m} 组',16,RED,'end' if k==130 else 'start',True)
    x,y=xy(stats[2]['bytes'],0);p.box(x-6,y-6,12,12,DARK);p.line(x,y-8,x,y-57,DARK)
    p.text(x-25,y-66,'保留回执  ·  0',17,DARK,bold=True)
    p.line(20,424,1140,424)
    m12, b12 = [sum(grid[n,12][i] for n in N) for i in [0,1]]
    kept = stats[2]
    diff = b12 - kept['bytes']
    if (m12, b12, kept['badPass'], kept['bytes'], diff) != (600,236152,0,228176,7976):
        raise ValueError('Budget comparison changed')
    p.panel(20,462,'c','相近的存储预算，截断日志和保全回执差多少？')
    p.text(27,505,'只留末 12 条',20,RED,bold=True)
    p.text(27,552,'回执全留，另留末 8 条进度',20,DARK,bold=True)
    for j,(size,miss,c) in enumerate([(b12,m12,RED),(kept['bytes'],kept['badPass'],DARK)]):
        y=505+47*j
        p.text(423,y,f'{size:,} 字节',20,INK,'end')
        p.line(454,y-7,805,y-7,GRID,4)
        end=454+351*miss/744
        p.line(454,y-7,end,y-7,c,5)
        p.dot(end,y-7,6,c)
        p.text(836,y,f'误放 {miss} / 744',20,c,bold=True)
    p.text(1134,530,f'少 {diff:,} 字节',19,DARK,'end',True)
    p.line(20,579,1140,579)
    p.text(23,611,'992 组合成回放，含 744 组异常。三类异常逐个位置注入。字节为全批 JSON 总量，横条从 0 到 744 组。',18,DIM)
    p.save('retention')


def suite(rows):
    def run(name):
        return subprocess.check_output([sys.executable, '-B', '-I', '-S', name], cwd=ROOT, timeout=30)
    a,b = [json.loads(x) for x in run('suite-check/demo.py').splitlines()]
    if (a['passed'], b['passed'], a['verdict'], b['verdict']) != (2,2,'match','review') or not (
            b['missing'][0].endswith('.test_total') and b['extra'][0].endswith('.test_label')):
        raise SystemExit('Suite example changed')
    if not run('counterexample.py').strip().endswith(b'names alone accepted 56 | full check rejected 56'):
        raise ValueError('Unexpected negative control')
    matrix = [[sum(r[j] for r in rows if r[2]==kind) for j in (3,4,5,5)]
              for kind in ['delete','replace','repeat']]
    for joint in [False, True]:
        counts=[0]*4
        for n,i,edit,*_ in rows:
            if edit != 'delete':
                continue
            names=[f'case-{j}' for j in range(n)]
            left=names[:i]+names[i+1:] if joint else names
            frozen=dict(scope='sample',source=hashlib.sha256(b'sample').hexdigest(), tests=names)
            local=dict(frozen, tests=left)
            seen=dict(frozen, tests=[[k, 'skip' if k==names[i] else 'pass'] for k in left])
            statuses=[len(left)!=len(seen['tests']),set(left)!={k for k,_ in seen['tests']},
                      compare(local,seen)['verdict']=='review',compare(frozen,seen)['verdict']=='review']
            counts=[x+y for x,y in zip(counts,statuses)]
        matrix.append(counts)
    if matrix != [[56,56,56,56],[0,56,56,56],[56,0,56,56],[0,0,56,56],[0,0,0,56]]:
        raise ValueError('Unexpected detection matrix')
    p=Plot('实跑名单变化及五种故障下的检出数',550)
    p.panel(22,39,'a','两轮测试，分别跑了哪两项？')
    p.panel(488,39,'b','每种错误各试 56 个位置，拦下了几次？')
    for j,run in enumerate([a,b]):
        y=91+123*j
        p.text(26,y,f'第 {j+1} 次   {run["passed"]} / 2 通过',20,bold=True)
        p.text(421,y,run['verdict'],20,[DARK,RED][j],'end',True)
        p.line(26,y+14,421,y+14)
        p.text(28,y+54,'test_item',21,DIM)
        p.text(212,y+54,['test_total','test_label'][j],21,[DARK,RED][j],bold=True)
    p.text(27,322,'少了 test_total，多了 test_label。',19,INK)
    p.text(27,357,'测试数量相同，测到的功能变了。',19,DIM)
    for j,label in enumerate(['计数','名称集合','逐项核对','独立基线']):
        x=735+j*114
        p.text(x,87,label,18,INK,'middle',j==3)
        for i,row in enumerate(matrix):
            y=103+i*55
            if j==0:p.text(490,y+32,['删掉一项','换掉一项','多跑一次','跳过一项','两份名单共同漏项'][i],19)
            c=DARK if row[j] else RED
            if i==4:p.box(x-53,y,106,47,'#ede5d8' if row[j] else '#fff2ec')
            p.text(x,y+32,f'{row[j]} / 56',19,c,'middle',True)
    p.line(20,387,1140,387)
    p.panel(22,430,'c','再改一个字段，把正确的缺席名单配上错误的放行判定')
    p.text(24,474,'只查缺席名单',19);p.text(191,474,'误放 56 / 56',21,RED,bold=True)
    p.text(489,474,'同时核对名单和裁决',19);p.text(716,474,'误放 0 / 56',21,DARK,bold=True)
    p.text(24,523,'名单长度为 5、6、7、9、13、16。独立基线列使用另存的原名单逐项核对。图 c 复用删除位置。',18,DIM)
    p.save('suite')


def median(pairs):
    from statistics import median as middle
    known=[(8,5)]*2
    p=Plot('丢了两对计时，什么能证明耗时减半？',558)
    p.panel(21,38,'a','两条可能的补查结果，分别排序后看中间两项')
    for x,label in [(23,'再查到的计时对'),(306,'原耗时，从小到大'),(635,'候选耗时，从小到大'),(992,'中位耗时降幅')]:
        p.text(x,87,label,18,DIM)
    p.line(21,101,1138,101)
    for i,found in enumerate([[(8,5),None],[(20,0),(20,0)]]):
        sample=known+found
        decision=inspect_rows(sample,5000)['status']
        if decision!=['refuted','proved'][i]:raise ValueError('Unexpected witness')
        y=143+i*95
        p.text(23,y,['(8, 5) 和未知','(20, 0) 和 (20, 0)'][i],21,INK,bold=True)
        p.text(23,y+32,['第四对任取非负值','两对均已补齐'][i],17,DIM)
        centers=[]
        for j,x in enumerate([284,607]):
            values=sorted(pair[j] for pair in sample if pair is not None)
            if None in sample:
                v=values[0];labels=[f'≤{v}',str(v),str(v),f'≥{v}']
            else:labels=list(map(str,values))
            centers.append(middle(values))
            p.box(x+62,y-27,122,39,'#eadcc5')
            for k,val in enumerate(labels):p.text(x+31+61*k,y,val,22,DARK if k in (1,2) else DIM,'middle',k in (1,2))
            p.text(x+123,y+33,f'中位数 {centers[-1]:g}',18,INK,'middle')
        c=[RED,DARK][i]
        p.text(1053,y,f'{100*(1-centers[1]/centers[0]):.1f}%',24,c,'middle',True)
        p.text(1053,y+33,['未达 50%','达到 50%'][i],18,c,'middle')
    p.line(21,302,1138,302)
    p.panel(21,344,'b','回到只知道两对 (8, 5) 的起点，目标从 37.50% 上调一个基点，补查方向就反过来')
    for x,t in [(24,'降幅门槛'),(260,'可能证明，至少再查'),(569,'可能推翻，至少再查'),(876,'若第三对仍为 (8, 5)')]:p.text(x,386,t,18,DIM)
    for i,bp in enumerate([3750,3751,5000]):
        start=inspect_rows(known+[None]*2,bp)
        third=inspect_rows(known+[(8,5),None],bp)
        if (start['prove'],start['refute']) != [(1,2),(2,1),(2,1)][i]:raise ValueError('Unexpected limit')
        y=420+i*37
        p.text(23,y,f'{bp/100:.2f}%',20,INK,bold=True)
        for j,k in enumerate(['prove','refute']):
            x=[261,569][j];c=[DARK,RED][j];number=start[k]
            p.line(x,y-7,x+55*number,y-7,c,7);p.text(x+134,y,f'{number} 对',19,c,bold=True)
        yes=third['status']=='proved'
        p.text(877,y,'达标' if yes else '未达标',19,DARK if yes else RED,bold=True)
    p.text(23,538,'原计划 4 对。上图为两种假设，米色底标出中间两项。下图为最有利结果下的补查下界，实际未必够。',18,DIM)
    p.save('median')


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--check']):
        raise SystemExit('Usage: python figures.py [--check]')
    grid, stats, pairs, rows = gather()
    suite(rows)
    receipt(grid,stats)
    median(pairs)
    print('5 CSVs and 6 vector figures', 'verified' if sys.argv[1:] else 'written')
