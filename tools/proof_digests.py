# Proofreading of the digests against the decision texts they were written from, and of their prose.
# 1. Header facts: docket number, date, division or En Banc, ponente, as printed at the top of the decision.
# 2. Prose: doubled words, spacing, straight quotes, unknown words, sentence ends, over-long sentences, names spelled two ways.
import re, sys, glob, os, json, importlib.util, collections
ROOT = '/home/claude/gablettub/ph-jurisprudence-chatbot/2005-2025_datacleaned/'
HERE = os.path.dirname(os.path.abspath(__file__))
D = []
for f in sorted(glob.glob(HERE + '/digests/*.py')):
    spec = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for d in m.D: d['_f'] = os.path.basename(f)
    D += m.D
MON = 'January February March April May June July August September October November December'.split()
issues = []
def flag(d, kind, msg): issues.append((d['_f'], d['n'], kind, msg))
for d in D:
    p = ROOT + d['src']
    if not os.path.exists(p): flag(d, 'source', 'file missing ' + d['src']); continue
    head = open(p, encoding='utf-8', errors='replace').read(9000)
    m = re.search(r'\[\s*(G\.\s*R\.[^\]]{3,300}?),\s*([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})\s*\]', head)
    if not m: flag(d, 'header', 'no docket line found'); continue
    dock, mon, day, yr = m.group(1), m.group(2), int(m.group(3)), m.group(4)
    num = d['k'].split()[1]
    if num not in dock.replace(' ', ''): flag(d, 'docket', f"key {num} not in decision header: {dock[:60]}")
    want = f"{mon} {day}, {yr}"
    if want not in d['c']: flag(d, 'date', f"decision is dated {want}; digest cites: {d['c']}")
    div = re.match(r'\s*(EN BANC|FIRST DIVISION|SECOND DIVISION|THIRD DIVISION|SPECIAL [A-Z]+ DIVISION)', head)
    if div:
        dv = div.group(1).title().replace('En Banc', 'En Banc')
        if not d['b'].startswith(dv): flag(d, 'bench', f"decision header says {dv}; digest says: {d['b'][:40]}")
    pm = re.search(r'(?:D\s*E\s*C\s*I\s*S\s*I\s*O\s*N|R\s*E\s*S\s*O\s*L\s*U\s*T\s*I\s*O\s*N)\.?\s+([A-Z][A-Za-zñÑ\-\.,\' ]{2,40}?),\s*(?:S\.A\.)?(?:ACTING\s+|Acting\s+)?(?:C\.)?\s*J\s*[\.,]?\s*:', head) or re.search(r'(?:RESPONDENTS?|APPELLANTS?|APPELLEE|PETITIONERS?)\.?\s+([A-Z][A-Za-zñÑ\-\.,\' ]{2,40}?),\s*(?:C\.)?\s*J\s*[\.,]?\s*:', head)
    if pm:
        pon = pm.group(1).strip().title().replace('De Castro', 'De Castro').replace(' Jr.', ', Jr.').replace(',,', ',')
        last = re.sub(r'[^a-z]', '', pon.lower().replace('jr', '').replace('sr', ''))
        mine = re.sub(r'[^a-z]', '', d['b'].split('·')[1].lower().replace('jr', '').replace('sr', '').replace('resolution', '')) if '·' in d['b'] else ''
        if last[:6] not in mine: flag(d, 'ponente', f"decision header: {pm.group(1).strip()}; digest: {d['b'].split('·')[1].strip() if '·' in d['b'] else d['b']}")
    else: flag(d, 'ponente?', 'could not read the ponente from the header: ' + re.sub(r'\s+', ' ', head[200:330]))
    # the label that stands directly before the ponente line decides; capitals elsewhere (for example in assigned errors) do not
    lab = re.search(r'\b(D\s*E\s*C\s*I\s*S\s*I\s*O\s*N|R\s*E\s*S\s*O\s*L\s*U\s*T\s*I\s*O\s*N)\b\s+(?:PER CURIAM|[A-ZÑ][A-Za-zñÑ .,\-]{1,40}?,\s*(?:C\.\s*)?J\.?\s*:)', head[:9000])
    isres = lab.group(1).replace(' ', '').startswith('R') if lab else bool(re.search(r'R\s*E\s*S\s*O\s*L\s*U\s*T\s*I\s*O\s*N', head[:9000].split('SO ORDERED')[0][:9000]))
    if ('Resolution' in d['b']) != isres: flag(d, 'kind', 'Decision/Resolution label differs from the header')
    # every year and peso figure quoted in the digest should occur in the decision
    body = open(p, encoding='utf-8', errors='replace').read()
    txt = ' '.join([d['q'], d['f'], d['h']] + d['r'])
    for y in set(re.findall(r'\b(19[0-9]{2}|20[0-2][0-9])\b', d['f'])):
        if y not in body: flag(d, 'year', f"{y} appears in the facts but not in the decision text")
    for amt in set(re.findall(r'₱([\d,]+(?:\.\d+)?)', txt)):
        if amt not in body and amt.replace(',', '') not in body.replace(',', ''): flag(d, 'amount', f"₱{amt} not found in the decision text")
    for dt in set(re.findall(r'((?:%s) \d{1,2}, \d{4})' % '|'.join(MON), d['f'] + ' ' + d['h'])):
        mo, dy, yy = re.match(r'(\w+) (\d+), (\d+)', dt).groups()
        alts = [dt, f"{dy} {mo} {yy}", f"{mo} {int(dy):02d}, {yy}", f"{mo} {dy} , {yy}", f"{dy} th day of {mo}, {yy}", f"{dy}th day of {mo}, {yy}", f"{dy} {mo}, {yy}"]
        if not any(a in body for a in alts) and not re.search(r'%s\s*(?:st|nd|rd|th)?\s*day of\s*%s,?\s*%s' % (dy, mo, yy), body) and not re.search(r'%s\s+%s\s*,\s*%s' % (mo, dy, yy), body): flag(d, 'date-in-facts', f"{dt} not found in the decision text")
    # every proper name in the facts should occur in the decision (accents and case ignored)
    import unicodedata
    def _plain(x): return ''.join(ch for ch in unicodedata.normalize('NFD', x) if unicodedata.category(ch) != 'Mn').lower()
    pb = _plain(body)
    GENERIC = {'Supreme', 'Several', 'Thirty', 'Earlier', 'Decree', 'Presidential', 'Republic', 'Court', 'Appeals', 'According', 'Later', 'Meanwhile', 'When', 'After', 'Before', 'There', 'They', 'That', 'This', 'Both', 'Only', 'Each', 'Other', 'Under', 'Clearances', 'Goods', 'Police', 'Soldiers'}
    global _VOCAB
    if '_VOCAB' not in globals():
        _VOCAB = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vocab_lower.txt')).read().split())
    def _names(t):
        out = set()
        for m in re.finditer(r"\b[A-ZÑ][a-zñáéíóú]{3,}\b", t):
            before = t[:m.start()].rstrip()
            if (not before or before[-1] in '.?!:“') and m.group(0).lower() in _VOCAB: continue   # an ordinary word opening a sentence is not a name
            out.add(m.group(0))
        return out
    for nm in sorted(_names(d['f']) - GENERIC):
        if _plain(nm) not in pb and _plain(nm).rstrip('s') not in pb: flag(d, 'name-in-facts', f"{nm} appears in the facts but not in the decision text")
# ---- prose
WORDS = set(w.strip().lower() for w in open('/usr/share/dict/words', errors='ignore')) if os.path.exists('/usr/share/dict/words') else None
names = collections.Counter()
import importlib.util as _iu
_sp = _iu.spec_from_file_location('digest_threads', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'digest_threads.py')); _tm = _iu.module_from_spec(_sp); _sp.loader.exec_module(_tm)
TH = [{'_f': 'digest_threads.py', 'n': 'bridge: ' + b['a'] + ' / ' + b['b'], '_parts': {'why': b['why']}, '_ask': '?'} for b in getattr(_tm, 'B', [])] + [{'_f': 'digest_threads.py', 'n': 'course overview', '_parts': {'p%d' % (i + 1): x for i, x in enumerate(getattr(_tm, 'OVERVIEW', []))}, '_ask': '?'}] + [{'_f': 'digest_threads.py', 'n': 'thread: ' + t['title'], '_parts': {**{'p%d' % (i + 1): x for i, x in enumerate(t['text'])}, 'ask': t['ask'], 'approach': t['approach']}, '_ask': t['ask']} for t in _tm.T]
for d in D + TH:
    if '_parts' in d: parts = d['_parts']
    else:
        parts = {'q': d['q'], 'f': d['f'], 'h': d['h'], 'doc': d['doc'], 'note': d['note']}
        for i, r in enumerate(d['r']): parts['r%d' % (i + 1)] = r
    for k, t in parts.items():
        if re.search(r'\b(\w+) \1\b', t) and not re.search(r'\b(that that|had had)\b', t): flag(d, 'doubled', k + ': ' + re.search(r'\b(\w+) \1\b', t).group(0))
        if '  ' in t or re.search(r'\s[,.;:?]', t) or re.search(r'[,;:][A-Za-z]', t): flag(d, 'spacing', k + ': ' + (re.search(r'.{12}(?:  |\s[,.;:?]|[,;:][A-Za-z]).{8}', t) or [''])[0] if re.search(r'.{12}(?:  |\s[,.;:?]|[,;:][A-Za-z]).{8}', t) else k)
        if '"' in t or "'" in t: flag(d, 'straight-quote', k + ': ' + t[max(0, t.find("'") - 15):t.find("'") + 15] if "'" in t else k)
        if t.count('“') != t.count('”'): flag(d, 'quotes-unbalanced', k)
        if t.count('(') != t.count(')'): flag(d, 'brackets', k)
        if not re.search(r'[.?”)]$', t): flag(d, 'ending', k + ': …' + t[-25:])
        if re.search(r'[a-z]\.[A-Z]', t): flag(d, 'missing-space', k + ': ' + re.search(r'.{10}[a-z]\.[A-Z].{10}', t).group(0))
        for s in re.split(r'(?<=[.?])\s+', t):
            if len(s.split()) > 62: flag(d, 'long-sentence', f"{k}: {len(s.split())} words: {s[:60]}…")
        if re.search(r'\b(colour|honour|favour|labour|behaviour|centre|defence|offence|judgement|organis|recognis|realis|licence|programme|whilst|amongst)\w*', t): flag(d, 'british', k + ': ' + re.search(r'\b(colour|honour|favour|labour|behaviour|centre|defence|offence|judgement|organis|recognis|realis|licence|programme|whilst|amongst)\w*', t).group(0))
        if re.search(r'—|–(?!\d)', t): flag(d, 'dash', k)
        if WORDS:
            for w in re.findall(r"\b[a-z][a-z]{3,}\b", t):
                if w not in WORDS and w.rstrip('s') not in WORDS and w.rstrip('ed') not in WORDS and w.rstrip('ing') not in WORDS and w[:-1] not in WORDS and w[:-2] not in WORDS and w[:-3] not in WORDS: names[w] += 1
        for nm in re.findall(r"\b[A-Z][a-zñ]+(?:[- ][A-Z][a-zñ]+)*\b", t): pass
    if not (d.get('q') or d.get('_ask')).endswith('?'): flag(d, 'question', 'does not end with a question mark')
    if re.search(r'\b(clearly|obviously|very|really|simply put|it is important to note)\b', ' '.join(parts.values()), re.I): flag(d, 'filler', re.search(r'.{20}\b(clearly|obviously|very|really|simply put|it is important to note)\b.{15}', ' '.join(parts.values()), re.I).group(0))
print(len(D), 'digests and', len(TH), 'thread, bridge and overview texts checked;', len(issues), 'points to look at')
for i in issues: print(' ·', i[0], '|', i[1][:34], '|', i[2], '|', i[3][:170])
if WORDS: print('words not in the dictionary:', ', '.join(f"{w}×{n}" for w, n in sorted(names.items()))[:1500])
