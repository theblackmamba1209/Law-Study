# Reading aid: print the parts of a decision needed to digest it.
import sys, re, json
ROOT = '/home/claude/gablettub/ph-jurisprudence-chatbot/2005-2025_datacleaned/'
def show(f, intro=2600, mid=1800, end=1700, kw=None):
    t = open(ROOT + f, encoding='utf-8', errors='replace').read()
    # cut footnotes
    cut = None
    for m in re.finditer(r'SO ORDERED\.?', t): cut = m
    body = t[:cut.end()] if cut else t
    tail = t[cut.end():cut.end() + 700] if cut else ''
    print('=' * 8, f, len(t), 'chars; body', len(body))
    print(body[:intro])
    for pat in [r'\b(?:The )?Issues?\b(?: Presented| Before the Court| for Resolution)?', r'(?:The |Our |This )?(?:Court.s )?Ruling(?: of the Court)?\b', r'\bWe (?:rule|hold|find)\b|The petition (?:is|lacks|has)|We (?:grant|deny|dismiss)']:
        ms = [m for m in re.finditer(pat, body) if m.start() > intro]
        if ms:
            m = ms[0]
            print('\n--- [%s @%d]' % (pat[:28], m.start())); print(body[m.start():m.start() + mid])
    if kw:
        for k in kw:
            for m in list(re.finditer(k, body))[:2]:
                print('\n--- {%s @%d}' % (k, m.start())); print(body[max(0, m.start() - 300):m.start() + 900])
    w = [m for m in re.finditer(r'WHEREFORE|ACCORDINGLY,|IN VIEW (?:WHERE|THERE)OF|IN (?:VIEW|LIGHT) OF (?:THE|ALL)', body)]
    s = w[-1].start() if w else len(body) - end
    s = max(s - 900, 0)
    print('\n--- [END]'); print(body[s:][:end + 900]); print('--- [after]', tail)
if __name__ == '__main__':
    a = sys.argv[1:]
    kw = [x[3:] for x in a if x.startswith('kw=')]
    for f in [x for x in a if not x.startswith('kw=')]: show(f, kw=kw)
