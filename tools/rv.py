import sys, re
ROOT = '/home/claude/gablettub/ph-jurisprudence-chatbot/2005-2025_datacleaned/'
HOLD = r'(?:We|we|The Court|this Court|the Court|This Court) (?:so |thus |therefore |now |also |likewise |further )?(?:hold|rule|find|agree|disagree|declare|conclude|cannot|sustain|uphold|reject|affirm|strike|do not|is not|is convinced|believe)|(?:is|are|was) (?:un)?constitutional|(?:is|are) (?:void|valid|invalid)|strict scrutiny|grave abuse of discretion (?:when|in)|no merit|bereft of merit|meritorious|impressed with merit|test (?:is|of)|requisites|elements|the following (?:requirements|conditions)'
def view(f, intro=2300, iss=1300, nsk=26, end=1500, pat=None):
    t = open(ROOT + f, encoding='utf-8', errors='replace').read()
    cut = [m for m in re.finditer(r'SO ORDERED\.?', t)]
    body = t[:cut[-1].end()] if cut else t
    print('\n' + '=' * 10, f, len(t), 'chars; body', len(body)); print(body[:intro])
    ms = [m for m in re.finditer(r'\b(?:The )?(?:Sole |Core |Main |Pivotal )?Issues?\b(?: Presented| Before the Court| for Resolution| Raised)?|issues? (?:to be resolved|for (?:our|the Court.s) (?:resolution|consideration))|assign(?:s|ed)? the following|following (?:issues|errors|grounds)', body) if m.start() > intro]
    st = intro
    if ms: st = ms[0].start(); print('\n--- [ISSUE @%d]' % st); print(body[st:st + iss])
    w = [m for m in re.finditer(r'WHEREFORE|ACCORDINGLY,|IN VIEW (?:WHERE|THERE)OF|IN (?:VIEW|LIGHT) OF (?:THE|ALL)', body)]
    e = max((w[-1].start() if w else len(body) - end) - 700, 0)
    print('\n--- [SKELETON]'); p = re.compile(pat or HOLD); k = 0
    mid = body[st + iss:e]
    for s in re.split(r'(?<=[.?!])\s+(?=[A-Z])', mid):
        if p.search(s) and 70 < len(s) < 480:
            print('•', s); k += 1
            if k >= nsk: break
    print('\n--- [END]'); print(body[e:][:end + 700]); print('--- [after]', t[len(body):len(body) + 260])
if __name__ == '__main__':
    a = sys.argv[1:]; kw = {}
    for x in [x for x in a if '=' in x]:
        k, v = x.split('=', 1); kw[k] = v if k == 'pat' else int(v)
    for f in [x for x in a if '=' not in x]: view(f, **kw)
