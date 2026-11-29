# Index the local decision-text corpus by docket number.
import os, re, json, sys
ROOT = '/home/claude/gablettub/ph-jurisprudence-chatbot/2005-2025_datacleaned'
HEAD = re.compile(r'\[\s*((?:G\.\s*R\.|A\.\s*M\.|A\.\s*C\.|UDK|B\.\s*M\.|I\.P\.I\.|OCA)[^\]]{3,400}?),\s*([A-Z][a-z]+\.?\s+\d{1,2},\s+\d{4})\s*\]')
NUM = re.compile(r'(?:Nos?\.?\s*)?((?:L-)?\d{3,6}(?:-\d{2,6})?|(?:RTJ|MTJ|P|SB|CA|OCA)[\w\-. ]*?-\d{2,4}-\d{2,5}(?:-\w+)?|\d{2}-\d{1,2}-\d{1,3}-\w+)')
idx = {}; meta = {}
n = 0
for d, _, fs in os.walk(ROOT):
    for f in fs:
        p = os.path.join(d, f)
        with open(p, encoding='utf-8', errors='replace') as fh: head = fh.read(3000)
        m = HEAD.search(head)
        n += 1
        if not m: continue
        dock, date = m.group(1), m.group(2)
        kind = 'GR' if dock.startswith('G') else re.sub(r'[^A-Z]', '', dock[:6])
        rest = head[m.end():m.end()+500]
        t = re.split(r'\b(?:D\s*E\s*C\s*I\s*S\s*I\s*O\s*N|R\s*E\s*S\s*O\s*L\s*U\s*T\s*I\s*O\s*N)\b', rest)[0].strip()
        meta[p[len(ROOT)+1:]] = {'dock': dock, 'date': date, 'title': t[:300]}
        for x in NUM.findall(dock):
            k = kind + ' ' + x.strip()
            idx.setdefault(k, []).append(p[len(ROOT)+1:])
json.dump({'idx': idx, 'meta': meta}, open('/home/claude/work/cl2/corpus_index.json', 'w'))
print(n, 'files;', len(meta), 'with headers;', len(idx), 'docket keys')
