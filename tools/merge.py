import json, re

RAW = '/tmp/ntfy.txt'
STORE = 'wishes.json'


def clean(s, n):
    if not isinstance(s, str):
        return ''
    s = re.sub(r'[\x00-\x1f\x7f]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'[<>]', '', s)
    s = re.sub(r'https?://\S+', '', s)
    return s.strip()[:n]


try:
    with open(STORE, encoding='utf-8') as f:
        old = json.load(f)
except Exception:
    old = []
if not isinstance(old, list):
    old = []

seen = set()
for w in old:
    if isinstance(w, dict) and w.get('t'):
        seen.add(w.get('id') or (w.get('t', '') + '|' + str(w.get('at', ''))))

new = []
try:
    with open(RAW, encoding='utf-8') as f:
        lines = f.read().splitlines()
except Exception:
    lines = []

for line in lines:
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except Exception:
        continue
    if o.get('event') != 'message' or not o.get('message'):
        continue
    try:
        m = json.loads(o['message'])
    except Exception:
        continue
    if not isinstance(m, dict):
        continue
    t = clean(m.get('t', ''), 60)
    n = clean(m.get('n', ''), 10)
    if not t:
        continue
    wid = m.get('id') or o.get('id') or ('n' + str(o.get('time', 0)))
    if wid in seen:
        continue
    seen.add(wid)
    new.append({
        'id': str(wid)[:64],
        't': t,
        'n': n,
        'at': int(o.get('time') or m.get('at') or 0),
    })

allw = [w for w in old + new if isinstance(w, dict) and w.get('t')]
allw.sort(key=lambda w: w.get('at') or 0)
if len(allw) > 3000:
    allw = allw[-3000:]

with open(STORE, 'w', encoding='utf-8') as f:
    f.write(json.dumps(allw, ensure_ascii=False, separators=(',', ':'), indent=0))

print('total=%d new=%d' % (len(allw), len(new)))
