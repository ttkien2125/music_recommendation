"""Hand-computed checks for the evaluator (Bước 4).
Run: .venv\\Scripts\\python -m pytest scripts/tests -q
"""

import numpy as np
import pytest

from scripts.bench.evaluate import bucket_of, evaluate, per_query, recommend


class Q:
    def __init__(self, targets, history):
        self.targets = [np.array(t, np.int64) for t in targets]
        self.history = [np.array(h, np.int64) for h in history]

    def __len__(self):
        return len(self.targets)


def test_recall_ndcg_by_hand():
    recs = np.array([[5, 1, 9, 2, -1, -1, -1, -1, -1, -1]])
    rec, ndcg, hit = per_query(recs, [np.array([1, 2, 7])])
    assert rec[0] == pytest.approx(2 / 3)
    dcg = 1 / np.log2(3) + 1 / np.log2(5)                 # hits at ranks 2 and 4
    idcg = 1 + 1 / np.log2(3) + 1 / np.log2(4)            # 3 targets
    assert ndcg[0] == pytest.approx(dcg / idcg) and hit[0] == 1


def test_target_outside_catalog_counts_in_denominator():
    # Item 7 cannot be scored by the model; it still counts in recall and IDCG.
    support = np.array([0, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    recs = np.array([[1, 2] + [-1] * 8])
    q = Q([[1, 2, 7]], [[]])
    r = evaluate(recs, q, support)
    assert r["recall@10"] == pytest.approx(2 / 3)
    assert r["coverage_ceiling"] == pytest.approx(2 / 3)
    assert r["recall_by_bucket"]["2-4"] == 1.0 and r["recall_by_bucket"]["0"] == 0.0


def test_recommend_removes_history_and_unscorable():
    scores = np.array([[9, 8, 7, 6, 5, 4, 3, 2, 1, 0.5, 0.1, -np.inf]], np.float32)
    q = Q([[3]], [[0, 1]])
    recs = recommend(lambda idx: scores[idx], q)
    assert list(recs[0]) == [2, 3, 4, 5, 6, 7, 8, 9, 10, -1]   # 0, 1 heard; 11 cannot be scored


def test_user_without_history_and_empty_targets():
    scores = np.tile(np.arange(12, dtype=np.float32), (2, 1))
    q = Q([[11], []], [[], []])
    recs = recommend(lambda idx: scores[idx], q)
    assert recs[0, 0] == 11
    r = evaluate(recs, q, np.ones(12, int))
    assert r["recall@10"] == pytest.approx(0.5)                # second query contributes 0


def test_buckets():
    assert list(bucket_of(np.array([0, 1, 2, 4, 5, 9, 10, 500]))) == [0, 1, 2, 2, 3, 3, 4, 4]
