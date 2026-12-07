"""Evaluation (Bước 4) — protocol md/REPORT.md §3.6–3.7.

recommend(): top-K from a score function over the full catalog, after removing the query's history
and items the model cannot score (-inf).
evaluate(): Recall@10, NDCG@10, HitRate@10 (mean over queries) + long-tail metrics.

Long-tail metrics are pooled over all (query, target) pairs:
  recall_by_bucket[b] = hits on targets in bucket b / targets in bucket b
  coverage_ceiling    = targets the model can score / all targets
"""

import numpy as np

K = 10
BUCKETS = ((0, 0, "0"), (1, 1, "1"), (2, 4, "2-4"), (5, 9, "5-9"), (10, np.inf, ">=10"))


def bucket_of(support):
    """Bucket index per item from the number of distinct listeners in the learning data."""
    out = np.empty(len(support), np.int8)
    for b, (lo, hi, _) in enumerate(BUCKETS):
        out[(support >= lo) & (support <= hi)] = b
    return out


def cap_per_artist(cand, item_artist, k, cap):
    """First k items of the ranked candidate list with at most `cap` items per artist (-1 padded)."""
    out, seen = [], {}
    for i in cand:
        a = item_artist[i]
        if seen.get(a, 0) < cap:
            out.append(i)
            seen[a] = seen.get(a, 0) + 1
            if len(out) == k:
                break
    return np.asarray(out + [-1] * (k - len(out)), np.int64)


def recommend(score_fn, queries, k=K, batch=64, max_per_artist=0, item_artist=None):
    """score_fn(idx) -> float32 array (len(idx), n_items); -inf = cannot score.
    max_per_artist > 0: at most that many songs of one artist in the top-k (needs item_artist).
    Returns int array (n_queries, k) of item codes, -1 where fewer than k items are scorable."""
    n = len(queries)
    out = np.full((n, k), -1, np.int64)
    pool = k * 50 if max_per_artist else k
    for start in range(0, n, batch):
        idx = np.arange(start, min(start + batch, n))
        s = np.asarray(score_fn(idx), np.float32)
        for j, q in enumerate(idx):
            s[j, queries.history[q]] = -np.inf
        if max_per_artist:
            top = np.argpartition(-s, pool, axis=1)[:, :pool]
            val = np.take_along_axis(s, top, axis=1)
            order = np.argsort(-val, axis=1, kind="stable")
            top, val = np.take_along_axis(top, order, axis=1), np.take_along_axis(val, order, axis=1)
            for j in range(len(idx)):
                out[idx[j]] = cap_per_artist(top[j][np.isfinite(val[j])], item_artist, k, max_per_artist)
            continue
        top = np.argpartition(-s, k, axis=1)[:, :k]
        val = np.take_along_axis(s, top, axis=1)
        order = np.argsort(-val, axis=1, kind="stable")
        top, val = np.take_along_axis(top, order, axis=1), np.take_along_axis(val, order, axis=1)
        top[~np.isfinite(val)] = -1
        out[idx] = top
    return out


def per_query(recs, targets, k=K):
    """Per-query arrays: recall, ndcg, hit."""
    disc = 1.0 / np.log2(np.arange(2, k + 2))
    rec, ndcg, hit = (np.zeros(len(targets)) for _ in range(3))
    for q, (r, t) in enumerate(zip(recs, targets)):
        if len(t) == 0:
            continue
        g = np.isin(r[:k], t) & (r[:k] >= 0)
        n_hit = g.sum()
        rec[q] = n_hit / len(t)
        ndcg[q] = (disc[g]).sum() / disc[:min(len(t), k)].sum()
        hit[q] = float(n_hit > 0)
    return rec, ndcg, hit


def evaluate(recs, queries, support, scorable=None, pop=None, n_items=None, k=K):
    """support: distinct listeners per item in the learning data (buckets);
    scorable: bool per item the model can score (None = support > 0);
    pop: listens per item in the learning data (mean popularity of recommendations)."""
    targets = queries.targets
    rec, ndcg, hit = per_query(recs, targets, k)
    scorable = support > 0 if scorable is None else scorable
    pop = support if pop is None else pop
    n_items = len(support) if n_items is None else n_items
    bucket = bucket_of(support)

    all_t = np.concatenate(targets) if len(targets) else np.zeros(0, np.int64)
    hit_t = np.concatenate([t[np.isin(t, r)] for r, t in zip(recs, targets)]) if len(targets) else all_t
    by_bucket, share = {}, {}
    for b, (_, _, name) in enumerate(BUCKETS):
        n_b = int((bucket[all_t] == b).sum())
        share[name] = round(n_b / max(len(all_t), 1), 4)
        by_bucket[name] = round(float((bucket[hit_t] == b).sum() / n_b), 4) if n_b else None
    shown = recs[recs >= 0]
    return {
        "queries": len(targets),
        "recall@10": float(rec.mean()), "ndcg@10": float(ndcg.mean()), "hit@10": float(hit.mean()),
        "coverage_ceiling": float(scorable[all_t].mean()) if len(all_t) else 0.0,
        "recall_by_bucket": by_bucket, "target_share_by_bucket": share,
        "catalog_coverage": float(len(np.unique(shown)) / n_items),
        "mean_log_pop": float(np.log1p(pop[shown]).mean()) if len(shown) else 0.0,
        "_per_query": {"recall": rec, "ndcg": ndcg},
    }


def next_item_ranks(score_fn, n, target, catalog, batch=64):
    """Scenario C: rank of the single target among catalog items (1 = best). Ties are ranked
    pessimistically (the target is placed after every item with the same score). Targets outside
    the catalog get rank = inf (always a miss)."""
    ranks = np.full(n, np.inf)
    for start in range(0, n, batch):
        idx = np.arange(start, min(start + batch, n))
        s = np.asarray(score_fn(idx), np.float32)
        s[:, ~catalog] = -np.inf
        t = target[idx]
        st = s[np.arange(len(idx)), t]
        r = (s >= st[:, None]).sum(axis=1)
        ok = catalog[t] & np.isfinite(st)
        ranks[idx[ok]] = r[ok]
    return ranks


def sparse_next_item_ranks(S, base, target, catalog):
    """Same ranks as next_item_ranks for scores = S (sparse, n × items) + base (dense per item, shared),
    without building dense score rows. Items with no entry in a row of S score exactly base[i]."""
    S = S.tocsr().astype(np.float64)
    S.sum_duplicates()
    base = np.asarray(base, np.float64)
    cat_idx = np.flatnonzero(catalog)
    base_cat_sorted = np.sort(base[cat_idx])
    ranks = np.full(S.shape[0], np.inf)
    for q in range(S.shape[0]):
        t = target[q]
        if not catalog[t]:
            continue
        a, b = S.indptr[q], S.indptr[q + 1]
        cols, vals = S.indices[a:b], S.data[a:b]
        in_cat = catalog[cols]
        cols, vals = cols[in_cat], vals[in_cat]
        hit = np.flatnonzero(cols == t)
        st = base[t] + (vals[hit].sum() if len(hit) else 0.0)
        sc = base[cols] + vals
        n_nz = int((sc >= st).sum())                                       # items with a sparse entry
        n_base = len(base_cat_sorted) - np.searchsorted(base_cat_sorted, st, side="left")
        n_base -= int((base[cols] >= st).sum())                            # remove those counted above
        ranks[q] = n_nz + n_base
    return ranks


def next_item_metrics(ranks, ks=(5, 10, 20)):
    out = {}
    for k in ks:
        hit = ranks <= k
        out[f"recall@{k}"] = float(hit.mean())
        out[f"ndcg@{k}"] = float(np.where(hit, 1 / np.log2(np.minimum(ranks, 1e9) + 1), 0).mean())
    return out


def bootstrap_ci(values, n=1000, seed=42, alpha=0.05):
    """Percentile CI of the mean, resampling queries (one per user)."""
    rng = np.random.default_rng(seed)
    values = np.asarray(values)
    means = values[rng.integers(0, len(values), (n, len(values)))].mean(axis=1)
    return float(np.quantile(means, alpha / 2)), float(np.quantile(means, 1 - alpha / 2))
