"""Every word American English and British English spell differently, found with macOS's own two dictionaries.
A pair counts when the US dictionary takes the American word, the British one rejects it, and the British one takes the respelling. Writes sources/spellings.txt."""
import os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def rejected(ws, lang):
    "The words a dictionary does not know. Eight processes share the list."
    ws = list(ws); ask = lambda part: subprocess.run([R + '/proofs/spell', lang], input='\n'.join(part), capture_output=True, text=True).stdout.split('\n')
    with ThreadPoolExecutor(8) as pool: return {w for out in pool.map(ask, [ws[i::8] for i in range(8)]) for w in out}
def known(ws, lang): no = rejected(ws, lang); return [w for w in ws if w not in no]
def forms(w):
    e = w[:-1] if w.endswith('e') else w; d = w + w[-1]
    out = [w, w + 's', w + 'ed', w + 'ing', w + 'er', w + 'ers', w + 'ly', w + 'ful', w + 'less', w + 'able', w + 'ist', w + 'hood', w + 'ism', w + 'ite', w + 'ment', w + 'ness', 're' + w, 'un' + w, 'dis' + w, 'mis' + w]
    if e != w: out += [e + x for x in ('ed', 'ing', 'er', 'ers', 'able', 'ation', 'ations')]
    if w.endswith('y'): out += [w[:-1] + x for x in ('ies', 'ied', 'ier', 'iest', 'ily', 'iness')]
    return out
web2 = {w.strip() for w in open('/usr/share/dict/words') if w.strip().isalpha() and w[0].islower() and len(w) > 3}
common = [w for l in open(os.path.expanduser('~/repos/Lingua-Franklin/proofs/common.txt')) for w in l.split() if w.isalpha()]
base = sorted(web2 | set(common)); ok = known(base, 'en'); print(len(ok), 'US words', flush=True)
no = rejected(ok, 'en_GB'); more = sorted(no & set(ok) | {f for w in ok if w in no or re.search('[aeiou][lpt]$', w) for f in forms(w)})      # only words Britain spells differently, and verbs that double their last letter; us = known(more, 'en'); print(len(us), 'with endings', flush=True)
us = known(more, 'en'); print(len(us), 'with endings', flush=True)
bad = rejected(us, 'en_GB'); us = [w for w in us if w in bad]; print(len(us), 'the British dictionary rejects')
SWAP = [('or', 'our'), ('iz', 'is'), ('yz', 'ys'), ('ol', 'oul'), ('log', 'logue'), ('ense', 'ence'), ('ens', 'enc'), ('gray', 'grey'), ('ll', 'l'), ('l', 'll'), ('e', 'ae'), ('e', 'oe'), ('sk', 'sc'), ('z', 's'), ('ow', 'ough'), ('f', 'ph'), ('num', 'nium'), ('ja', 'jya'), ('paj', 'pyj'), ('must', 'moust'), ('arti', 'arte'), ('let', 'lette'), ('elry', 'ellery'), ('neuver', 'noeuvre'), ('neuverab', 'noeuvrab'), ('neuvering', 'noeuvring'), ('neuvered', 'noeuvred'),
        ('ging', 'geing'), ('dgm', 'dgem'), ('lty', 'lity'), ('p', 'pp'), ('t', 'tt'), ('s', 'ss'), ('g', 'gg'), ('m', 'mm'), ('mme', 'mmme'), ('ck', 'que'), ('k', 'que'), ('i', 'y'), ('y', 'i'), ('ter', 'tre'), ('ber', 'bre'), ('ter', 'tr'), ('ber', 'br'), ('per', 'pre'), ('cher', 'chre'), ('ger', 'gre'), ('fer', 'fre'), ('ct', 'x'), ('am', 'amme'), ('a', 'ae'), ('u', 'ou'), ('nt', 'nct'), ('ward', 'wards'), ('dr', 'dhr'), ('eo', 'aeo'), ('ax', 'axe'), ('x', 'xe'), ('able', 'eable'), ('ay', 'ey'), ('oc', 'och'), ('um', 'ium')]
def near(w):
    for a, b in SWAP:
        for m in re.finditer(f'(?={a})', w): yield w[:m.start()] + b + w[m.start() + len(a):]
one = {w: list(dict.fromkeys(near(w))) for w in us}; allc = sorted({c for cs in one.values() for c in cs}); no = rejected(allc, 'en_GB'); pairs = {}
for w, cs in one.items():
    good = [c for c in cs if c not in no]
    if good: pairs[w] = good
left = [w for w in us if w not in pairs]; two = {w: list(dict.fromkeys(c2 for c in one[w] for c2 in near(c) if c2 != w)) for w in left}; allc = sorted({c for cs in two.values() for c in cs}); print(len(allc), 'second tries'); no = rejected(allc, 'en_GB')
for w, cs in two.items():
    good = [c for c in cs if c not in no]
    if good: pairs[w] = good
open(R + '/proofs/pairs.txt', 'w').write('\n'.join(f'{w} {" ".join(c)}' for w, c in sorted(pairs.items())) + '\n'); open(R + '/proofs/left.txt', 'w').write('\n'.join(w for w in us if w not in pairs) + '\n')
print(len(pairs), 'pairs,', sum(len(c) > 1 for c in pairs.values()), 'with more than one respelling')
# ---- by hand: pairs the dictionaries cannot settle, because the British one also takes the American word ----
DROP = 'untiled adz goi neger negers wally unoffensive dexterously dexterousness philter philters'.split()
MORE = '''liter litre|liters litres|titer titre|titers titres|skeptic sceptic|skeptics sceptics|skeptical sceptical|skeptically sceptically|skepticism scepticism|catalog catalogue|catalogs catalogues|cataloged catalogued|cataloging cataloguing|dialog dialogue|dialogs dialogues|analog analogue|plow plough|plows ploughs|plowed ploughed|plowing ploughing|sulfur sulphur|aging ageing
judgment judgement|judgments judgements|acknowledgment acknowledgement|acknowledgments acknowledgements|licorice liquorice|ischemia ischaemia|ischemic ischaemic|leukemic leukaemic|paresthesia paraesthesia|multistory multistorey|czar tsar|czars tsars|cozy cosy|coziness cosiness|cozily cosily|woolen woollen|woolens woollens|favorite favourite|caroling carolling|caroler caroller|carolers carollers|maneuver manoeuvre|jewelry jewellery
meters metres|specialty speciality|specialties specialities|ax axe|anymore any_more|percent per_cent|yogurt yoghurt|mustache moustache|esthetic aesthetic|esthetics aesthetics|archeology archaeology|archeologist archaeologist|archeologists archaeologists|omelet omelette|furor furore|pedophile paedophile|pedophiles paedophiles|homeopathy homoeopathy'''
fin = {w: c[0] for w, c in pairs.items() if w not in DROP}; todo = [(w, re.sub('iz(?=e|i|a)', 'is', b)) for w, b in fin.items() if re.search('iz(e|i|a)', b)]; no = rejected([b for _, b in todo], 'en_GB'); fin |= {w: b for w, b in todo if b not in no}
# travel, traveled, travelled: the British dictionary lets some of these pass, so ask for the doubled form
V = [w for w in ok if w.endswith('l') and not w.endswith('ll') and re.search('[aeiou][^aeiou]+[aeiou]+l$', w) or w in ('dial', 'fuel', 'duel', 'trial')]; D = [(w + e, w + 'l' + e) for w in V for e in ('ed', 'ing', 'er', 'ers', 'or', 'ors', 'ous', 'ously', 'ings')]
no, nob = rejected([a for a, _ in D], 'en'), rejected([b for _, b in D], 'en_GB'); fin |= {a: b for a, b in D if a not in no and b not in nob and a not in DROP}
fin |= dict(p.split() for p in MORE.replace('\n', '|').split('|')); open(R + '/sources/spellings.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in sorted(fin.items())) + '\n'); print(len(fin), 'in sources/spellings.txt')
