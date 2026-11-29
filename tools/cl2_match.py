import json, re, unicodedata
C = json.load(open('/home/claude/work/cl2/corpus_index.json'))
idx, meta = C['idx'], C['meta']
s = json.load(open('site/data/syllabus.json'))
c = [c for c in s['courses'] if c['id'] == 'cl2'][0]
def norm(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    t = re.sub(r'\b(vs?\.?|versus)\b', ' v ', t)
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
STOP = set('the of and et al jr sr inc co corp corporation company philippines philippine people republic v in re hon city municipality'.split())
def toks(t): return [w for w in norm(t).split() if w not in STOP and len(w) > 2]
# title token index
tix = {}
for p, m in meta.items():
    for w in set(toks(m['title'][:200])): tix.setdefault(w, set()).add(p)
out = []; seen = {}
topic = ''; sec = ''
for i, it in enumerate(c['items']):
    if it.get('t') != 'c': continue
    n, cite = it['n'], it.get('c', '')
    key = norm(n) + '|' + norm(cite)
    hit = None; how = ''
    m = re.search(r'G\.?\s*R\.?\s*(?:Nos?\.?)?\s*((?:L-)?\d{4,6})', cite)
    if m:
        k = 'GR ' + m.group(1)
        if k in idx:
            # confirm by name token overlap
            cands = idx[k]
            best = None
            for p in cands:
                ov = len(set(toks(n)) & set(toks(meta[p]['title'])))
                if best is None or ov > best[0]: best = (ov, p)
            hit, how = best[1], 'gr' + ('' if best[0] else '?')
    if not hit:
        m = re.search(r'A\.?\s*M\.?\s*(?:No\.?)?\s*([\w\-]+-\d+[\w\-]*)', cite)
        if m and ('AM ' + m.group(1)) in idx: hit, how = idx['AM ' + m.group(1)][0], 'am'
    if not hit:
        y = re.findall(r'(?:19|20)\d\d', cite)
        tk = toks(n)
        if tk and y:
            sets = [tix.get(w, set()) for w in tk]
            cand = set.intersection(*sets) if all(sets) else set()
            cand = [p for p in cand if meta[p]['date'][-4:] in y]
            if len(cand) == 1: hit, how = cand[0], 'name+year'
            elif len(cand) > 1: how = 'ambig%d' % len(cand)
    out.append({'i': i, 'n': n, 'c': cite, 'topic': it.get('topic', ''), 'links': it.get('links', []), 'file': hit, 'how': how,
                'title': meta[hit]['title'][:120] if hit else '', 'dock': meta[hit]['dock'] if hit else '', 'date': meta[hit]['date'] if hit else ''})
json.dump(out, open('/home/claude/work/cl2/match.json', 'w'), indent=0)
from collections import Counter
print(len(out), 'items;', sum(1 for o in out if o['file']), 'matched;', len({o['file'] for o in out if o['file']}), 'distinct files')
print(Counter(o['how'] for o in out))
for o in out:
    if o['how'] == 'gr?': print('  ?', o['n'], '|', o['c'], '=>', o['title'][:70])
