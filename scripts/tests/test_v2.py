"""v2: artist terms (v1 unchanged when off), per-artist cap, cold-start seed choice, genre rules."""

import numpy as np
import scipy.sparse as sp

from scripts.bench import hybrid
from scripts.bench.cold import pick_seeds
from scripts.bench.evaluate import cap_per_artist
from scripts.bench.v2_signals import COARSE_NAME, coarse_of


def _fake_signals(n_art=4):
    S = sp.csr_matrix(np.array([[0, 1, 0, 0], [1, 0, 0.5, 0], [0, 0.5, 0, 0], [0, 0, 0, 0]], np.float32))
    G = np.eye(n_art, 3, dtype=np.float32)
    return {"S": S, "G": {"coarse": G, "fine": G}, "coarse_names": ["x", "y", "z"]}


def test_artist_terms_equal_v1_when_off():
    aff = np.array([[0.5, 0.5, 0, 0]], np.float32)
    p = {**hybrid.DEFAULTS, "art_w": 4.0}
    assert np.allclose(hybrid.artist_terms(aff, p), 4.0 * np.log(aff + 1e-5))


def test_beta_lifts_similar_unheard_artist(monkeypatch):
    monkeypatch.setattr(hybrid, "_SIGNALS", _fake_signals())
    aff = np.array([[1.0, 0, 0, 0]], np.float32)
    p = {**hybrid.DEFAULTS, "art_w": 4.0, "beta": 0.5}
    t = hybrid.artist_terms(aff, p)[0]
    assert t[1] > t[2] == t[3]                         # artist 1 is similar to the heard artist 0
    assert np.isclose(t[0], 4.0 * np.log(1.0 + 1e-5), atol=1e-6)  # heard artist: S has no self loop


def test_genre_profile(monkeypatch):
    monkeypatch.setattr(hybrid, "_SIGNALS", _fake_signals())
    aff = np.array([[1.0, 0, 0, 0]], np.float32)
    t = hybrid.artist_terms(aff, {**hybrid.DEFAULTS, "gen_w": 2.0})[0]
    assert np.allclose(t, [2.0, 0, 0, 0])


def test_cap_per_artist():
    ia = np.array([0, 0, 0, 1, 1, 2])
    assert cap_per_artist(np.array([0, 1, 2, 3, 4, 5]), ia, 4, 2).tolist() == [0, 1, 3, 4]
    assert cap_per_artist(np.array([0, 1, 2]), ia, 3, 1).tolist() == [0, -1, -1]


def test_pick_seeds_most_played_then_recent():
    items = np.array([5, 6, 5, 7, 6, 5, 8])
    artists = np.array([1, 2, 1, 3, 2, 1, 4])
    a, s = pick_seeds(items, artists, 2, 2, "top", np.random.default_rng(0))
    assert a.tolist() == [1, 2] and s.tolist() == [5, 6]


def test_coarse_rules():
    name = lambda t: {COARSE_NAME[k] for k in coarse_of(t)}
    assert name("indie rock") == {"Alternative"}
    assert name("heavy metal") == {"Metal"}
    assert name("classic rock") == {"Rock"}
    assert name("hip hop") == {"Rap/Hip Hop"}
    assert "Asian Music" in name("k-pop")
