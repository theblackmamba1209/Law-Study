# Case digests written from the decision text. Source: tools/digests/*.py (each exposes a list D).
# Output: data/digests.json {d:{key:digest}, by:{"course|name|cite":key}, stats:{course:{done,total,distinct}}}
# Runs after case_errata.py (it matches the syllabus as finally spelled) and adds `dghash` to the catalog.
import json, re, os, sys, glob, hashlib, importlib.util, unicodedata
SITE = '/home/claude/site/data/'
HERE = os.path.dirname(os.path.abspath(__file__))
D = []
for f in sorted(glob.glob(HERE + '/digests/*.py')):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for d in m.D: d['_file'] = os.path.basename(f)
    D += m.D
REQ = ('k', 'n', 'c', 'b', 'q', 'f', 'h', 'r', 'doc', 'note', 'src', 'v')
keys = {}
for d in D:
    for r in REQ: assert d.get(r), (d.get('n'), 'missing', r)
    assert d['v'] in ('full', 'parts'), d['n']
    assert isinstance(d['r'], list) and len(d['r']) >= 2, d['n']
    assert d['k'] not in keys, ('duplicate', d['k']); keys[d['k']] = d
    for fld in ('q', 'f', 'h', 'doc', 'note'):
        assert '  ' not in d[fld] and d[fld].strip() == d[fld], (d['n'], fld)
        assert d[fld][-1] in '.?”)', (d['n'], fld, d[fld][-20:])
def norm(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    t = re.sub(r'\b(vs?\.?|versus)\b', ' v ', t)
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', t)).strip()
def nums(cite):
    out = set()
    for m in re.finditer(r'G\.?\s*R\.?\s*(?:Nos?\.?)?\s*((?:L-)?\d{4,6})', cite): out.add('GR ' + m.group(1))
    return out
alias = {}
for d in D:
    for a in d.get('a', []): alias[norm(a)] = d['k']
syl = json.load(open(SITE + 'syllabus.json'))
by = {}; stats = {}; used = set()
for c in syl['courses']:
    items = [i for i in c['items'] if i.get('t') == 'c']
    done = 0; dist = set(); ddone = set()
    for it in items:
        dist.add(norm(it['n']) + '|' + (sorted(nums(it.get('c', ''))) or [norm(it.get('c', ''))])[0])
        k = None
        for x in nums(it.get('c', '')):
            if x in keys: k = x
        if not k: k = alias.get(norm(it['n']))
        if k:
            # the name must share a word with the digest title, so that a mistyped docket number cannot attach a stranger
            a = set(norm(it['n']).split()) - {'v', 'the', 'of', 'people', 'republic', 'jr', 'et', 'al', 'inc'}
            b = set(norm(keys[k]['n']).split())
            if a & b or alias.get(norm(it['n'])) == k:
                by[c['id'] + '|' + it['n'] + '|' + it.get('c', '')] = k; done += 1; used.add(k); ddone.add(k)
    if done: stats[c['id']] = {'done': done, 'total': len(items), 'distinct': len(dist), 'ddone': len(ddone)}
unused = [d['n'] for d in D if d['k'] not in used]
# ---- coherence: syllabus order, topic labels, cross-references and doctrine threads
order, topic = {}, {}
for c in syl['courses']:
    for it in c['items']:
        if it.get('t') != 'c': continue
        k = by.get(c['id'] + '|' + it['n'] + '|' + it.get('c', ''))
        if k and k not in order.setdefault(c['id'], []):
            order[c['id']].append(k); topic.setdefault(k, {})[c['id']] = it.get('topic') or ''
# names by which one digest may mention another: the title, its aliases, a few short forms used in the notes
SHORT = {'GR 208261': ['PAGCOR v. De Guzman'], 'GR 202943': ['DOH v. Philip Morris'], 'GR 156052': ['SJS v. Atienza'],
         'GR 153675': ['Hong Kong v. Olalia'], 'GR 207342': ['Hong Kong v. Muñoz'], 'GR 181409': ['Carungcong v. People']}
variants = {}
for d in D:
    v = {d['n'], *d.get('a', []), *SHORT.get(d['k'], [])}
    v |= {re.sub(r',? (Jr|Inc)\.$', '', x) for x in v}
    variants[d['k']] = sorted({x for x in v if len(x) >= 8}, key=len, reverse=True)
def mentions(text, self_k=None):
    out, seen = [], set()
    for k, vs in variants.items():
        if k == self_k: continue
        for v in vs:
            if re.search(r'(?<![\w])' + re.escape(v) + r'(?![\w])', text):
                if k not in seen: out.append([v, k]); seen.add(k)
                break
    return out
xref = {}
for d in D:
    t = ' '.join([d['q'], d['f'], d['h'], d['doc'], d['note']] + d['r'])
    m = mentions(t, d['k'])
    if m: xref[d['k']] = m
spec = importlib.util.spec_from_file_location('digest_threads', HERE + '/digest_threads.py'); tm = importlib.util.module_from_spec(spec); spec.loader.exec_module(tm)
threads = []
for t in tm.T:
    for k in t['keys']: assert k in keys, (t['id'], 'no digest', k)
    assert len(t['keys']) == len(set(t['keys'])) >= 2, t['id']
    body = ' '.join(t['text'] + [t['ask'], t['approach']])
    named = [k for _, k in mentions(body)]
    stray = [keys[k]['n'] for k in named if k not in t['keys']]
    assert not stray, (t['id'], 'names cases not in the thread', stray)
    missing = [keys[k]['n'] for k in t['keys'] if k not in named]
    assert not missing, (t['id'], 'lists cases its text never names', missing)
    threads.append({**{x: t[x] for x in ('id', 'c', 'title', 'keys', 'text', 'ask', 'approach')}, 'm': mentions(body)})
# a short label for lists: the name a student would say aloud
LABEL = {'GR 208261': 'PAGCOR', 'GR 202943': 'Philip Morris', 'GR 156052': 'SJS v. Atienza', 'GR 153675': 'Olalia', 'GR 207342': 'Muñoz',
         'GR 178923': 'Magno', 'GR 221318': 'Kabataan', 'GR 164774': 'Star Paper', 'GR 181409': 'Carungcong', 'GR 212140': 'Estrada',
         'GR 211362': 'Cudia', 'GR 206794': 'Bankers Association', 'GR 211356': 'Aquino', 'GR 161107': 'Fernando', 'GR 211833': 'Villanueva v. JBC', 'GR 160351': 'Villanueva v. People', 'GR 192565': 'Union Bank', 'GR 223451': 'Trillanes'}
def label(d):
    if d['k'] in LABEL: return LABEL[d['k']]
    a, _, b2 = d['n'].partition(' v. ')
    side = b2 if a in ('People', 'Republic') and b2 else a
    return re.sub(r',? (Jr|Inc|Sr)\.?$', '', side.split(',')[0]).strip()
ids = {t['id']: t for t in threads}
bridges = []
for b in getattr(tm, 'B', []):
    ta, tb = ids.get(b['a']), ids.get(b['b'])
    assert ta and tb, ('bridge to a missing thread', b['a'], b['b'])
    assert ta['c'] != tb['c'], ('a bridge must join two courses', b['a'], b['b'])
    named = [k for _, k in mentions(b['why'])]
    stray = [keys[k]['n'] for k in named if k not in ta['keys'] and k not in tb['keys']]
    assert not stray, ('bridge names cases in neither thread', b['a'], b['b'], stray)
    bridges.append({'a': b['a'], 'b': b['b'], 'why': b['why'], 'm': mentions(b['why'])})
out = {'d': {d['k']: {x: d[x] for x in ('n', 'c', 'b', 'q', 'f', 'h', 'r', 'doc', 'note', 'v')} for d in D}, 'by': by, 'stats': stats, 'n': len(D),
       'o': order, 'tp': topic, 'x': xref, 'th': threads, 'br': bridges, 'ov': getattr(tm, 'OVERVIEW', []), 's': {d['k']: label(d) for d in D}}
long_labels = [v for v in out['s'].values() if len(v.split()) > 3]
assert not long_labels, ('labels too long for lists', long_labels)
body = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
open(SITE + 'digests.json', 'w').write(body)
cat = json.load(open(SITE + 'catalog.json')); cat['dghash'] = hashlib.md5(body.encode()).hexdigest()[:10]; cat['digests'] = len(D)
json.dump(cat, open(SITE + 'catalog.json', 'w'), ensure_ascii=False, separators=(',', ':'))
words = sum(len(' '.join([d['q'], d['f'], d['h'], d['doc'], d['note']] + d['r']).split()) for d in D)
print(f"digests {len(D)} ({words} words) · {len(threads)} threads, {len(bridges)} bridges across courses · {sum(len(v) for v in xref.values())} cross-references · syllabus entries matched {len(by)} · " + ' '.join(f"{k}:{v['ddone']}/{v['distinct']}" for k, v in stats.items()) + (f" · NOT IN ANY SYLLABUS: {unused}" if unused else ''))
