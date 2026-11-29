import sys, re
ROOT = '/home/claude/gablettub/ph-jurisprudence-chatbot/2005-2025_datacleaned/'
# usage: rd2.py file start len [file start len ...]   |  rd2.py -g file pattern [ctx]
a = sys.argv[1:]
if a[0] == '-g':
    t = open(ROOT + a[1], encoding='utf-8', errors='replace').read(); ctx = int(a[3]) if len(a) > 3 else 500
    last = -10**9; k = 0
    for m in re.finditer(a[2], t):
        if m.start() - last < ctx: continue
        last = m.start(); k += 1
        if k > (int(a[4]) if len(a) > 4 else 6): break
        print('@%d:' % m.start(), t[max(0, m.start() - ctx // 3):m.start() + ctx].replace('\n', ' ')); print()
elif a[0] == '-s':   # skeleton: holding sentences
    t = open(ROOT + a[1], encoding='utf-8', errors='replace').read()
    cut = [m.end() for m in re.finditer(r'SO ORDERED', t)]; t = t[:cut[-1]] if cut else t
    pat = re.compile(a[2] if len(a) > 2 else r'(?:We|The Court|this Court|the Court) (?:so )?(?:hold|rule|find|agree|disagree|declare|conclude|cannot)|unconstitutional|strict scrutiny|valid exercise|grave abuse|due process|equal protection')
    seen = 0
    for s in re.split(r'(?<=[.?!])\s+(?=[A-Z])', t):
        if pat.search(s) and 60 < len(s) < 520:
            print('•', s); seen += 1
            if seen >= int(a[3]) if len(a) > 3 else seen >= 40: break
else:
    for i in range(0, len(a), 3):
        t = open(ROOT + a[i], encoding='utf-8', errors='replace').read()
        s, n = int(a[i + 1]), int(a[i + 2]); print('=== %s [%d:%d] of %d' % (a[i], s, s + n, len(t))); print(t[s:s + n])
