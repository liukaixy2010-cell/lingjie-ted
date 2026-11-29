# -*- coding: utf-8 -*-
"""Rebalance MCQ answer positions to avoid all-A bias, keeping blind-spot mappings aligned."""
import json, random, os

ROOT = r'C:\Users\Administrator\WorkBuddy\2026-11-29-11-43-32'
SRC = os.path.join(ROOT, 'ted-data', 'quiz-all.json')
DST = os.path.join(ROOT, 'ted-micro-listen', 'quiz-all.json')

random.seed(20261129)
data = json.load(open(SRC, encoding='utf-8'))
counter = 0
changed = 0
letter_fix = 0

for rec in data:
    for q in rec['questions']:
        opts = q['options']
        old_ans = q['answer']
        correct_text = opts[old_ans]
        # target position: cycle 0,1,2,3 with a little jitter, keep balanced
        target = counter % 4
        counter += 1
        if target == old_ans:
            # still shuffle other options sometimes
            pass
        others = [o for i, o in enumerate(opts) if i != old_ans]
        random.shuffle(others)
        new_opts = []
        oi = 0
        for pos in range(4):
            if pos == target:
                new_opts.append(correct_text)
            else:
                new_opts.append(others[oi]); oi += 1

        # remap blind: old wrong index -> new index
        old_blind = q['blind']
        new_blind = {}
        for old_i, text in old_blind.items():
            oi_int = int(old_i)
            opt_text = opts[oi_int]
            new_i = new_opts.index(opt_text)
            new_blind[str(new_i)] = text

        # fix explicit letter references in why (rare)
        why = q['why']
        if 'A 正确' in why and old_ans == 0:
            why = why.replace('A 正确', '首个选项 正确')
            letter_fix += 1

        q['options'] = new_opts
        q['answer'] = target
        q['blind'] = new_blind
        q['why'] = why
        if target != old_ans:
            changed += 1

json.dump(data, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('questions:', counter, 'repositioned:', changed, 'letter fixes:', letter_fix)
# verify
cnt = {}
for rec in data:
    for q in rec['questions']:
        cnt[q['answer']] = cnt.get(q['answer'], 0) + 1
        assert sorted(int(k) for k in q['blind'].keys()) == [i for i in range(4) if i != q['answer']]
        assert len(q['options']) == 4
print('new distribution:', cnt)
print('saved', DST, os.path.getsize(DST), 'bytes')
