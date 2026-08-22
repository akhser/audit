# -*- coding: utf-8 -*-
import json, re, pathlib
from collections import defaultdict
from itertools import combinations

rows = json.loads(pathlib.Path('../topical_coverage.json').resolve().read_text(encoding='utf-8'))['rows']
urls = [r['url'] for r in rows]

NUMERIC_LIKE = re.compile(r'^(\d+([.,]\d+)?|[a-z]?\d+[a-z]?|kvt|kw|m|t|tch|ch)$', re.IGNORECASE)


def tokenize(seg):
    seg = seg.rstrip('/').rsplit('/', 1)[-1]
    seg = seg[:-5] if seg.endswith('.html') else seg
    toks = re.split(r'[-_]', seg)
    return [t for t in toks if t]


def stem_tokens(seg):
    toks = tokenize(seg)
    return [t for t in toks if not NUMERIC_LIKE.match(t)]


groups = defaultdict(list)
for u in urls:
    parent = u.rsplit('/', 2)[-2] if u.count('/') > 3 else 'root'
    if u.endswith('/'):
        continue  # skip directory index pages
    stems = tuple(sorted(stem_tokens(u)))
    if not stems:
        continue
    groups[(parent, stems)].append(u)

# also do fuzzy grouping: within a parent dir, cluster by jaccard >= 0.6 of stem tokens
by_parent = defaultdict(list)
for u in urls:
    if u.endswith('/'):
        continue
    parent = u.rsplit('/', 2)[-2] if u.count('/') > 3 else 'root'
    by_parent[parent].append((u, set(stem_tokens(u))))

fuzzy_clusters = []
for parent, items in by_parent.items():
    used = set()
    for i, (u1, s1) in enumerate(items):
        if u1 in used or not s1:
            continue
        cluster = [u1]
        for j, (u2, s2) in enumerate(items):
            if i == j or u2 in used or not s2:
                continue
            inter = len(s1 & s2)
            union = len(s1 | s2)
            jac = inter / union if union else 0
            if jac >= 0.6:
                cluster.append(u2)
        if len(cluster) >= 2:
            for c in cluster:
                used.add(c)
            fuzzy_clusters.append((parent, cluster))

print("=== exact-stem groups (size>=2) ===")
exact = [(k, v) for k, v in groups.items() if len(v) >= 2]
for k, v in sorted(exact, key=lambda x: -len(x[1])):
    print(k[0], k[1], '->', len(v))
    for u in v:
        print('   ', u)

print()
print("=== fuzzy jaccard>=0.6 clusters (size>=2) ===")
for parent, cluster in sorted(fuzzy_clusters, key=lambda x: -len(x[1])):
    print(parent, '->', len(cluster))
    for u in cluster:
        print('   ', u)
