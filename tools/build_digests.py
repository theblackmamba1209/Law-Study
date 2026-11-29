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
out = {'d': {d['k']: {x: d[x] for x in ('n', 'c', 'b', 'q', 'f', 'h', 'r', 'doc', 'note', 'v')} for d in D}, 'by': by, 'stats': stats, 'n': len(D)}
body = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
open(SITE + 'digests.json', 'w').write(body)
cat = json.load(open(SITE + 'catalog.json')); cat['dghash'] = hashlib.md5(body.encode()).hexdigest()[:10]; cat['digests'] = len(D)
json.dump(cat, open(SITE + 'catalog.json', 'w'), ensure_ascii=False, separators=(',', ':'))
words = sum(len(' '.join([d['q'], d['f'], d['h'], d['doc'], d['note']] + d['r']).split()) for d in D)
print(f"digests {len(D)} ({words} words) · syllabus entries matched {len(by)} · " + ' '.join(f"{k}:{v['ddone']}/{v['distinct']}" for k, v in stats.items()) + (f" · NOT IN ANY SYLLABUS: {unused}" if unused else ''))
