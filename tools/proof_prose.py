"""Proofreading scan of everything we wrote ourselves (explanations, digests, lessons, interface text):
unknown lower-case words, doubled words, British spellings, spacing and punctuation slips."""
import json, glob, re, collections, os, sys
src = open('/home/claude/tools/build_admin.py').read(); ns = {}
exec(src[:src.index('fixes = collections.Counter()')].replace("for f in sorted(glob.glob(OCR + '/p*.txt')):", "for f in []:"), ns)
known = ns['known']
D = '/home/claude/site/data/'
texts = []
def walk(x, w, key=''):
    if isinstance(x, dict):
        for k, v in x.items(): walk(v, w, k)
    elif isinstance(x, list):
        for v in x: walk(v, w, key)
    elif isinstance(x, str) and len(x) > 3 and key not in ('u', 'url', 'id', 'c', 'cite', 'n', 'case', 'i', 'k') : texts.append((w + ':' + key, x))
SKIP = {'catalog.json', 'proofreading.json', 'syllabus.json', 'syllabus_index.json'}
for f in sorted(glob.glob(D + '*.json') + glob.glob(D + 'notes/*.json')):
    b = os.path.relpath(f, D)
    if b in SKIP: continue
    walk(json.load(open(f)), b)
js = open('/home/claude/site/assets/app.js').read()
for m in re.finditer(r"'((?:[^'\\\n]|\\.){12,})'|`((?:[^`\\]|\\.){12,})`", js):
    t = m.group(1) or m.group(2)
    t = re.sub(r'\$\{[^}]*\}', ' ', t); t = re.sub(r'<[^>]+>', ' ', t)
    if ' ' in t.strip() and not re.search(r'[{};=]|=>|\bfunction\b', t): texts.append(('app.js', t))
BRIT = re.compile(r'\b\w*(?:isation|ise[sd]?|ising|our(?:s|ed|ing|able|ite)?|ence[sd]?|ogue|llin?g|lled|tre)\b')
BR = {'favour','honour','labour','behaviour','colour','neighbour','organise','recognise','summarise','normalise','analyse','defence','offence','licence','judgement','programme','centre','travelled','cancelled','labelled','fulfil','enrol','practise','emphasise','criticise','authorise','realise','utilise','penalise','characterise','catalogue','cheque','grey','sceptical','whilst','amongst','learnt','judgements'}
unk = collections.Counter(); ex = {}; other = []
for w, t in texts:
    for m in re.finditer(r"[A-Za-z][A-Za-z’']*[A-Za-z]", t):
        word = m.group(0); base = re.sub(r"[’']s$", '', word)
        lw = base.lower()
        if any(lw.startswith(b) for b in BR): other.append(('british', w, word, t[max(0, m.start()-40):m.end()+30]))
        if base[0].islower() and not all(known(p) for p in re.split(r"[’']", base) if len(p) > 2):
            unk[base] += 1; ex.setdefault(base, (w, t[max(0, m.start()-45):m.end()+35]))
    for m in re.finditer(r'\b([A-Za-z]{2,})\s+\1\b', t):
        if m.group(1).lower() not in ('that', 'had', 'x', 'so', 'very', 'yes', 'no', 'bye', 'pari', 'ha'): other.append(('double', w, m.group(0), t[max(0, m.start()-40):m.end()+30]))
    for m in re.finditer(r'\s[,.;:](?=\s|$)|[a-z]\.[A-Z][a-z]|,,|\.\.(?!\.)|[a-z],[A-Za-z]|\( | \)|  +', t):
        if 'app.js' in w and m.group(0).strip() == '': continue
        other.append(('punct', w, m.group(0), t[max(0, m.start()-40):m.end()+30]))
json.dump({'unknown': [[k, n, ex[k][0], ex[k][1]] for k, n in unk.most_common()], 'other': other}, open('/home/claude/work/audit/prose_scan.json', 'w'), ensure_ascii=False, indent=0)
print('strings', len(texts), 'words', sum(len(t.split()) for _, t in texts), '| unknown lower-case', len(unk), '| other flags', len(other))
