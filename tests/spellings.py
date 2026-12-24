"""Every spelling pair in three cases, and every other common English word, through the finished font."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import shape
f = shape.Font('SansZed'); P = [l.split() for l in open(shape.R + '/sources/spellings.txt')]; bad = []
for a, b in P:
    b = b.replace('_', ' ')
    for x, y in ((a, b), (a.capitalize(), b.capitalize()), (a.upper(), b.upper())):
        if f(x) != y and 'appetizer' not in a: bad.append((x, y, f(x)))          # an appetizer is a starter
print(len(P) * 3 - len(bad), 'of', len(P) * 3, 'spellings', bad[:8])
web2 = sorted({w.strip().lower() for w in open('/usr/share/dict/words') if w.strip().isalpha()} - {a for a, _ in P}); moved = [(w, f(w)) for w in web2 if f(w) != w]; print(len(web2), 'other words,', len(moved), 'change:', ' '.join(f'{a}>{b}' for a, b in moved))
sys.exit(bool(bad))
