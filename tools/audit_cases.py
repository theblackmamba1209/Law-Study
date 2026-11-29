"""Case-law coherence audit: one registry of every case named anywhere in the study data, then checks that the
same case carries the same G.R. number and date everywhere, and that prose mentions agree with the registry."""
import json, glob, re, collections, os, sys
D = '/home/claude/site/data/'
ents = []   # (name, citation, where)
prose = []  # (text, where)
def walk(x, where, key=''):
    if isinstance(x, dict):
        n, c = x.get('n'), x.get('c')
        if isinstance(n, str) and isinstance(c, str) and re.search(r'\bv\.|\bvs\.|In re|In the Matter|People of', n):
            ents.append((n, c, where))
        for k, v in x.items(): walk(v, where, k)
    elif isinstance(x, list):
        for v in x: walk(v, where, key)
    elif isinstance(x, str) and len(x) > 25 and key not in ('u', 'url'):
        prose.append((x, where))
for f in sorted(glob.glob(D + '*.json') + glob.glob(D + 'cases/*.json') + glob.glob(D + 'notes/*.json')):
    b = os.path.relpath(f, D)
    if b in ('catalog.json', 'proofreading.json'): continue
    walk(json.load(open(f)), b)
def norm(n):
    n = re.sub(r'\([^)]*\)', ' ', n)
    n = re.sub(r'\bvs?\.?\b', ' v ', n, flags=re.I)
    n = re.sub(r'\b(the|et al\.?|jr\.?|sr\.?|inc\.?|corp\.?|corporation|co\.?|company|of the philippines|hon\.?|people of the philippines)\b', lambda m: 'people' if 'people' in m.group(0).lower() else ' ', n, flags=re.I)
    n = re.sub(r'[^a-z0-9 ]+', ' ', n.lower())
    return ' '.join(n.split())
def grs(c): return sorted(set(re.sub(r'\D', '', g) for g in re.findall(r'(?:G\.?\s?R\.?|A\.?\s?[MC]\.?|B\.?M\.?|UDK)[ .]*(?:Nos?\.?)?\s*([A-Z\-]*\d[\d\-]*(?:-[A-Z]+)?)', c)))
def years(c): return sorted(set(re.findall(r'\b(1[89]\d\d|20[0-2]\d)\b', c)))
by = collections.defaultdict(list)
for n, c, w in ents: by[norm(n)].append((n, c, w))
out = {'name_conflicts': [], 'gr_conflicts': [], 'prose_year': []}
reg = {}
for k, v in by.items():
    ys = collections.Counter(y for _, c, _ in v for y in years(c)[-1:])
    gs = collections.Counter(g for _, c, _ in v for g in grs(c)[:1])
    if len(ys) > 1 or len(gs) > 1:
        out['name_conflicts'].append({'k': k, 'years': dict(ys), 'grs': dict(gs), 'ex': [(n, c, w) for n, c, w in v][:6]})
    if ys: reg[k] = ys.most_common(1)[0][0]
bygr = collections.defaultdict(set)
for n, c, w in ents:
    for g in grs(c)[:1]:
        if len(g) >= 4: bygr[g].add(norm(n))
for g, ns in bygr.items():
    ns = list(ns)
    if len(ns) > 1:
        # tolerate containment
        a = [x for x in ns if not any(x != y and (x in y or set(x.split()) <= set(y.split())) for y in ns)]
        if len(a) > 1: out['gr_conflicts'].append({'gr': g, 'names': ns})
# prose mentions: "Name v. Name (1999)" or "Name v. Name, G.R. No. ..., Month d, yyyy"
short = collections.defaultdict(set)
for k, y in reg.items():
    short[k].add(y)
PM = re.compile(r"((?:[A-Z][\w.’'\-]+ ){0,4}[A-Z][\w.’'\-]+ v\. (?:[A-Z][\w.’'\-]+ ?){1,5})\s*\((\d{4})\)")
mention = collections.defaultdict(lambda: collections.defaultdict(list))
for t, w in prose:
    for m in PM.finditer(t):
        mention[norm(m.group(1))][m.group(2)].append((w, m.group(0)))
for k, ys in mention.items():
    if len(ys) > 1:
        out['prose_year'].append({'k': k, 'years': {y: len(v) for y, v in ys.items()}, 'ex': [v[0] for v in ys.values()]})
    elif k in reg and reg[k] not in ys:
        out['prose_year'].append({'k': k, 'registry': reg[k], 'years': {y: len(v) for y, v in ys.items()}, 'ex': [v[0] for v in ys.values()]})
json.dump(out, open('/home/claude/work/audit/cases_audit.json', 'w'), ensure_ascii=False, indent=1)
print('structured entries', len(ents), 'distinct', len(by), '| name conflicts', len(out['name_conflicts']), '| GR conflicts', len(out['gr_conflicts']), '| prose year conflicts', len(out['prose_year']), '| prose mentions', len(mention))
