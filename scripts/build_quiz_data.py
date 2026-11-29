# -*- coding: utf-8 -*-
"""Merge quiz part files, validate/fix, and emit batched SQL for cloud DB import."""
import json, csv, glob, os, base64, sys

ROOT = r'C:\Users\Administrator\WorkBuddy\2026-11-29-11-43-32'
PARTS = os.path.join(ROOT, 'ted-micro-listen', 'quizdata')
OUT = os.path.join(ROOT, 'ted-data')
os.makedirs(OUT, exist_ok=True)

SCHEDULE = os.path.join(ROOT, '短时长阅读排期表.csv')
VALID_URLS = set()
with open(SCHEDULE, encoding='utf-8-sig') as f:
    for r in list(csv.reader(f))[1:]:
        VALID_URLS.add(r[4].strip().rstrip('/').lower())

GENERIC_BLIND = '细节定位偏差：把演讲中的相关信息张冠李戴了。请回听对应段落，核对原文的措辞、数字与转折词。'


def fix_question(q):
    opts = list(q.get('options') or [])
    opts = [str(x) for x in opts][:4]
    while len(opts) < 4:
        opts.append('None of the above')
    a = q.get('answer')
    try:
        a = int(a)
    except Exception:
        a = 0
    if 1 <= a <= 4:          # tolerate 1-based answers
        a -= 1
    a = max(0, min(3, a))
    blind = dict(q.get('blind') or {})
    for j in range(4):
        if j == a:
            continue
        k = str(j)
        v = blind.get(k, blind.get(j))
        if not isinstance(v, str) or not v.strip():
            v = GENERIC_BLIND + '（易混点：' + opts[j][:60] + '）'
        blind[k] = v.strip()
    blind = {str(k): v for k, v in blind.items() if str(k) != str(a)}
    return {
        'q': str(q.get('q') or '').strip(),
        'options': opts,
        'answer': a,
        'why': str(q.get('why') or '').strip(),
        'blind': blind,
    }


def fix_vocab(v):
    return {
        'w': str(v.get('w') or '').strip(),
        'ph': str(v.get('ph') or '').strip(),
        'pos': str(v.get('pos') or '').strip(),
        'cn': str(v.get('cn') or '').strip(),
        'ex': str(v.get('ex') or '').strip(),
        'exCn': str(v.get('exCn') or '').strip(),
        'tip': str(v.get('tip') or '').strip(),
    }


def main():
    files = sorted(glob.glob(os.path.join(PARTS, 'part_*.json')))
    print('part files:', [os.path.basename(f) for f in files])
    merged, errors = [], []
    for f in files:
        try:
            with open(f, encoding='utf-8') as fh:
                arr = json.load(fh)
        except Exception as e:
            errors.append('%s: JSON parse error %s' % (os.path.basename(f), e))
            continue
        if not isinstance(arr, list):
            errors.append('%s: not a list' % os.path.basename(f))
            continue
        for i, item in enumerate(arr):
            url = (item.get('url') or '').strip()
            if url.rstrip('/').lower() not in VALID_URLS:
                errors.append('%s[%d]: url not in schedule -> %s' % (os.path.basename(f), i, url))
            qs = [fix_question(q) for q in (item.get('questions') or [])][:5]
            vs = [fix_vocab(v) for v in (item.get('vocab') or [])][:8]
            if len(qs) != 5:
                errors.append('%s[%d]: %d questions' % (os.path.basename(f), i, len(qs)))
            if len(vs) != 8:
                errors.append('%s[%d]: %d vocab' % (os.path.basename(f), i, len(vs)))
            merged.append({'url': url, 'title': item.get('title') or '',
                           'questions': qs, 'vocab': vs})
    print('merged records:', len(merged))
    print('errors:', len(errors))
    for e in errors[:30]:
        print('  !', e)
    if errors:
        print('ABORT: fix errors before importing')
        sys.exit(1)

    # dedupe by url
    seen, final = set(), []
    for m in merged:
        k = m['url'].rstrip('/').lower()
        if k in seen:
            continue
        seen.add(k)
        final.append(m)
    print('unique records:', len(final))

    allpath = os.path.join(OUT, 'quiz-all.json')
    with open(allpath, 'w', encoding='utf-8') as fh:
        json.dump(final, fh, ensure_ascii=False, separators=(',', ':'))
    print('saved', allpath, os.path.getsize(allpath), 'bytes')

    # emit SQL in batches
    def lit(s):
        return "'" + str(s).replace("'", "''") + "'"

    BATCH = 4
    batches = []
    for i in range(0, len(final), BATCH):
        vals = []
        for m in final[i:i + BATCH]:
            qj = json.dumps(m['questions'], ensure_ascii=False, separators=(',', ':'))
            vj = json.dumps(m['vocab'], ensure_ascii=False, separators=(',', ':'))
            vals.append('(%s,%s::jsonb,%s::jsonb)' % (lit(m['url']), lit(qj), lit(vj)))
        sql = ('INSERT INTO ted_quiz (talk_url, questions, vocab) VALUES '
               + ','.join(vals)
               + ' ON CONFLICT (talk_url) DO UPDATE SET questions=EXCLUDED.questions, '
                 'vocab=EXCLUDED.vocab, updated_at=now()')
        b64 = base64.b64encode(sql.encode('utf-8')).decode('ascii')
        p = os.path.join(OUT, 'sql_batch_%02d.txt' % (len(batches) + 1))
        with open(p, 'w', encoding='ascii') as fh:
            fh.write(b64)
        batches.append((p, len(b64), len(vals)))
    print('batches:', len(batches))
    for p, n, c in batches:
        print(' ', os.path.basename(p), n, 'b64 chars,', c, 'rows')


if __name__ == '__main__':
    main()
