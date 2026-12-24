"""Sans Zed: Katagami letters that spell the British way. Spellings change letter by letter, so the cursor still moves through a word; words that have another name in Britain change whole."""
import re, sys, os, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, words_zed as wz
font = lib.base_font('Sans', 700); W = lib.Words(font); U = lambda c: W.g(c.upper()) if len(c.upper()) == 1 and ord(c.upper()) in W.cm else W.g(c)
lookups, used, new, helpers, SPLIT = [], [], [], {}, {}
def lookup(lines):
    "One lookup, or several when the list is long: a subtable holds at most 64 KB."
    lines = list(lines)
    for i in range(0, len(lines), 900): n = f'k{len(used)}'; used.append(n); lookups.append(f'lookup {n} useExtension {{\n' + ''.join(f'  {l};\n' for l in lines[i:i+900]) + f'}} {n};')
def helper(pairs):
    "One letter to one glyph. What prints as several letters is a token until the last step, because engines disagree on what a rule may do after one of its letters has split."
    pairs = {a: b if ' ' not in b else SPLIT.setdefault(b, f'x{len(SPLIT)}') for a, b in pairs.items()}
    key = tuple(sorted(pairs.items()))
    if key not in helpers: helpers[key] = f'h{len(helpers)}'; lookups.append(f'lookup {helpers[key]} {{ ' + ' '.join(f'sub {a} by {b};' for a, b in pairs.items()) + f' }} {helpers[key]};')
    return helpers[key]
def token(name): new.append(name); return name
# ---- spellings: color, Color and COLOR in one rule ----
def forms(ch, i, n): k = '.o' if n == 1 else '.i' if i == 0 else '.f' if i == n - 1 else ''; return W.g(ch) + k, U(ch) + k
def edits(a, b):
    "Each letter of the American word, and the letters it prints in the British one."
    out = [c for c in a]
    for op, i, j, x, y in reversed(difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()):
        if op == 'replace':
            for k in range(i, j): out[k] = b[x + k - i] if k < j - 1 else b[x + k - i:y]
            if j - i > y - x: out[i:j] = [b[x + k] if k < y - x else '' for k in range(j - i)]
        elif op == 'delete': out[i:j] = [''] * (j - i)
        elif op == 'insert':
            if i: out[i-1] += b[x:y]
            else: out[0] = b[x:y] + out[0]
    return out
def spell(a, b, caps=False):
    "caps: a rule for capitals only, needed when the first letter becomes two."
    parts = []; n = len(a)
    for i, (ch, to) in enumerate(zip(a, edits(a, b))):
        lo, up = forms(ch, i, n); c = up if caps else f'[{lo} {up}]'
        if to != ch:
            low = ' '.join(W.g(x) for x in to.replace("_", " ")) or "drop"; high = " ".join(U(x) for x in to.replace("_", " ")) or "drop"
            if i == 0 and len(to) > 1 and not caps: high = ' '.join([U(to[0])] + [W.g(x) for x in to[1:]])
            c += f"' lookup {helper({up: high} if caps else {lo: low, up: high})}"
        else: c += "'"
        parts.append(c)
    return 'sub ' + ' '.join(parts)
pairs = [l.split() for l in open(f'{lib.ROOT}/sources/spellings.txt') if l.strip()]
# ---- words with another name ----
PRINT, FORMS = {}, {}
def cased(a, b, c):
    "The British word in the case the American one was typed in. A name keeps its capitals."
    if c == 'u': return b.upper()
    if c == 'l': return b
    if c == 'T': return ' '.join(x[:1].upper() + x[1:] for x in b.split(' '))
    return b[:1].upper() + b[1:]
vowel = lambda w: w[0].lower() in 'aeiou' and not w.lower().startswith('uni') or w == 'A&E'
def swap(a, b):
    for c, x in lib.cases(a).items():
        if x not in FORMS: FORMS[x] = t = token(f'w{len(FORMS)}'); PRINT[t] = cased(a, b, c)
for l in filter(str.strip, wz.WORDS.splitlines()):
    src, b = l.split(' = ')
    for a in src.split('|'):
        swap(a, b)
        if a.split(' ')[0] not in ('a', 'an', 'the', 'in', 'to', 'last', 'next', 'this', 'every', 'my', 'your') and vowel(a) != vowel(b): swap(('an ' if vowel(a) else 'a ') + a, ('an ' if vowel(b) else 'a ') + b)
# ---- dates and temperatures ----
D = [W.g(c) for c in '0123456789']; num = lambda n: ' '.join(W.g(c) for c in str(n)); sp, slash, comma = 'space', W.g('/'), W.g(',')
MONTHS = 'January February March April May June July August September October November December Jan Feb Mar Apr Jun Jul Aug Sept Sep Oct Nov Dec'.split(); MT = {}
for m in MONTHS:
    for x in (m, m.lower(), m.upper()): FORMS[x] = MT[x] = token(f'm{len(MT)}'); PRINT[MT[x]] = x
def rules():
    L = lookups; put = lookups.append
    put(W.fea()); put('@D = [' + ' '.join(D) + '];'); put('lookup gone { sub [' + ' '.join([sp, comma, *D]) + '] by drop; } gone;')
    lookup(["ignore sub @Ls @L' @L", "sub @Ls @L' lookup to_f", "sub @L' lookup to_i @L", "sub @L' lookup to_o"])
    words = sorted(FORMS.items(), key=lambda x: -len(x[0])); single = [(f, t) for f, t in words if len(f) == 1]
    lookup(f'sub {" ".join(W.spell(f))} by {t}' for f, t in words if len(f) > 1); lookup(f'sub {" ".join(W.spell(f))} by {t}' for f, t in single)
    P = sorted(pairs, key=lambda p: (-len(p[0]), p)); lookup([spell(a, b, True) for a, b in P if len(edits(a, b)[0]) > 1] + [spell(a, b) for a, b in P])
    lookup(f'sub @L{x} by @L' for x in 'ifo')
    # December 25, 2026: 25 December 2026
    M = '[' + ' '.join(MT.values()) + ']'; token('slot'); days = []; ends = [('', '')] + [(a + b, f'{W.g(a)} {W.g(b)}') for x in ('st', 'nd', 'rd', 'th') for a, b in (x, x.upper())]
    put('lookup open { ' + ' '.join(f'sub {t} by slot {t};' for t in MT.values()) + ' } open;'); lookup([f"ignore sub {M}' {sp} @D @D @D", f"ignore sub @D {sp} {M}'", f"sub {M}' lookup open {sp} @D"])
    for n in range(31, 0, -1):
        for e, gl in reversed(ends): t = token(f'd{n}{e}'); PRINT[t] = f'{n}{e} '; days.append((f"{M} {sp} {num(n)} {gl}", t))
    lookup(f"sub slot' lookup {helper({'slot': t})} {ctx}" for ctx, t in sorted(days, key=lambda x: -len(x[0].split())))
    put('lookup lost { sub @L by drop; } lost;'); DAY = '[' + ' '.join(t for _, t in days) + ']'; PL = '[' + ' '.join(t for _, t in days if t[-1].isdigit()) + ']'; go = "' lookup gone"
    lookup([f"sub {PL} {M} {sp}{go} @D{go} @D{go} {comma}{go} {sp} @D @D @D @D", f"sub {PL} {M} {sp}{go} @D{go} {comma}{go} {sp} @D @D @D @D", f"sub {PL} {M} {sp}{go} @D{go} @D{go}", f"sub {PL} {M} {sp}{go} @D{go}",
            f"sub {DAY} {M} {sp}{go} @D{go} @D{go} @L' lookup lost @L' lookup lost {comma}{go} {sp} @D @D @D @D", f"sub {DAY} {M} {sp}{go} @D{go} @L' lookup lost @L' lookup lost {comma}{go} {sp} @D @D @D @D", f"sub {DAY} {M} {sp}{go} @D{go} @D{go} @L' lookup lost @L' lookup lost", f"sub {DAY} {M} {sp}{go} @D{go} @L' lookup lost @L' lookup lost"])
    # 12/25/2026: 25/12/2026
    out = []
    for m in range(1, 13):
        for d in range(1, 32):
            for ms in {str(m), f'{m:02}'}:
                for ds in {str(d), f'{d:02}'}:
                    a, b = ms + '/' + ds, ds + '/' + ms; line = []
                    if a == b: continue
                    for i, ch in enumerate(a):
                        to = b[i] if i < len(a) - 1 else b[i:]
                        line.append(f"{W.g(ch)}'" + (f' lookup {helper({W.g(ch): " ".join(W.g(x) for x in to)})}' if to != ch else ''))
                    out.append('sub ' + ' '.join(line) + f' {slash} @D @D')
    lookup([f"ignore sub [@D {slash}] @D' ", *out])
    # 72°F: 22°C
    deg = W.g('°'); f = {t: round((t - 32) * 5 / 9) for t in range(-40, 451)}; hot = []
    for t, c in sorted(f.items(), key=lambda x: -len(str(x[0]))):
        s, o = str(abs(t)), str(abs(c)); s = ('-' if t < 0 else '') + s; o = ('-' if c < 0 else '') + o; line = []
        for i, ch in enumerate(s):
            to = (o[i:] if i == len(s) - 1 else o[i:i+1]); to = to if len(o) >= len(s) or i < len(o) else ''
            line.append(f"{W.g(ch)}'" + ('' if to == ch else f' lookup {helper({W.g(ch): " ".join(W.g(x) for x in to) or "drop"})}'))
        for tail in (f"{deg}' {W.g('F')}' lookup {helper({W.g('F'): W.g('C')})}", f"{deg}' {sp}' {W.g('F')}' lookup {helper({W.g('F'): W.g('C')})}", f"{sp}' {deg}' {W.g('F')}' lookup {helper({W.g('F'): W.g('C')})}", f"{sp}' {W.fahr}' lookup {helper({W.fahr: W.celsius})}"): hot.append('sub ' + ' '.join(line) + ' ' + tail)
    lookup([f"ignore sub [@D period hyphen comma] @D'"] + hot)
    Z = FORMS['Z']; token('zz'); PRINT['zz'] = 'ZED'; put(f'lookup zz {{ sub {Z} by zz; }} zz;'); lookup([f"sub [{' '.join(W.g(chr(c)) for c in range(65, 91))}] {sp} {Z}' lookup zz"])
    lookup(f'sub {t} by {" ".join(W.g(c) for c in x)}' for t, x in PRINT.items()); lookup(f'sub {t} by {b}' for b, t in SPLIT.items()); new.extend(SPLIT.values())
def main():
    for f, t in (('degrees fahrenheit', 'degrees Celsius'), ('degrees Fahrenheit', 'degrees Celsius')): FORMS[f] = W.fahr = token('fa'); PRINT['fa'] = 'degrees Fahrenheit'
    new.remove('fa'); W.celsius = token('ce'); PRINT['ce'] = 'degrees Celsius'
    rules(); defs = [l for l in lookups if l.startswith(('@', 'lookup to_'))]; rest = [l for l in lookups if l not in defs]
    first = [l for l in rest if l.startswith(('lookup h', 'lookup gone', 'lookup lost', 'lookup open'))]; main_ = [l for l in rest if l not in first]
    fea = 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n' + '\n'.join(defs + first + main_) + '\nfeature calt {\n' + ''.join(f'  lookup {n};\n' for n in used) + '} calt;\n'
    lib.finish(font, fea, W.extra + new + ['drop'], 'Sans Zed', 'SansZed'); lib.save(font, 'SansZed')
if __name__ == '__main__': main()
