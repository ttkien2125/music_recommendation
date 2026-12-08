"""New catalogue (Deezer, recent music) and the "Bài mới" shelf of the demo app (plan_new_songs_online.md §5, §7.2).

Songs: cache/deezer/new_catalog.jsonl + new_catalog_vpop.jsonl (scripts/external/deezer_fetch.py), de-duplicated
by Deezer track id and by (artist, title). Song ids of the new catalogue start at the old catalogue size
(song_id = n_items + j) and artist ids at n_artists + k for artists outside the old catalogue, so both catalogues
share one id space in the API.

Shelf score of a new song by artist X (same form as the v2 artist term, applied to Deezer artists):
    art_w · log(P[X] + beta · Σ_Y sim(X, Y) P[Y] + art_eps)  +  gen_w · cos(genre profile, genre(X))
    + PRIOR_W · log(1 + Deezer rank)                          (orders songs of the same artist, §5.4)
P: the user's artist profile on Deezer artists = old-catalogue history/seeds (mapped through Deezer) plus
SESSION_W × the artists of the current session (old and new songs). sim: Deezer "related" lists of both
catalogues, 1 − (rank − 1)/20, symmetrised by max. beta, gen_w, art_eps, art_w: the locked Acold parameters
(the shelf user is "cold" towards the new catalogue). Genres: coarse Deezer genres (album genre ids; for
artists of the old catalogue their v2 genre row).

Shelf = team-draft of "model" (score above, one song per artist) and "popular" (most popular new songs on
Deezer, the same for everyone): the H1 test of the pilot. Candidates: the SHELF_PER_ARTIST most popular
readable songs of every artist. "popular": the top song of the artists with most Deezer fans, taken in turn from each region (POPULAR_REGIONS).
"""

import json
import re
import unicodedata
from collections import defaultdict

import numpy as np
import scipy.sparse as sp

from scripts.bench.data import CACHE_DIR
from scripts.bench.v2_signals import COARSE_ID, COARSE_NAME, N_RELATED

FILES = (CACHE_DIR / "deezer" / "new_catalog.jsonl", CACHE_DIR / "deezer" / "new_catalog_vpop.jsonl")
OLD_ARTISTS = CACHE_DIR / "deezer" / "catalog_artists.jsonl"
SHELF_PER_ARTIST = 2
PICKED_PER_ARTIST = 5        # candidates of an artist the tester picked in the form (shelf(extra=...))
SESSION_W = 2.0
PRIOR_W = 0.1
VIET = re.compile("[ăâêôơưạảấầẩẫậắằẳẵặẻẽếềểễệỉịỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.I)   # as deezer_fetch: no đ/ẹ/ọ
POPULAR_REGIONS = ("usuk", "vpop", "kpop", "A", "intl")
REGION_NAME = {"A": "Nghệ sĩ trong kho cũ", "usuk": "Âu Mỹ", "intl": "Quốc tế", "kpop": "K-pop", "vpop": "V-pop"}


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", str(s).lower())).strip()


def fold(s):
    """Lower case without Vietnamese/Latin diacritics (đ -> d), for accent-insensitive search."""
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def _read_jsonl(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:          # a line cut by an interrupted crawl
                continue
    return out


class NewCatalog:
    def __init__(self, n_items, n_artists, old_artist_name, G_old):
        """n_items, n_artists: old catalogue sizes; old_artist_name: display names of old artists;
        G_old: (n_artists × 20) coarse genre rows of old artists (v2 signals)."""
        self.base_item, self.base_artist = n_items, n_artists
        dz_of_old = {}                               # old artist code -> Deezer artist id
        rel_edges = []                                # (deezer a, deezer b, sim)
        for d in _read_jsonl(OLD_ARTISTS):
            if d.get("deezer"):
                dz_of_old[d["code"]] = d["deezer"]["id"]
                for r, x in enumerate(d.get("related") or [], 1):
                    rel_edges.append((d["deezer"]["id"], x["id"], 1 - (r - 1) / N_RELATED))
        recs = [d for f in FILES if f.exists() for d in _read_jsonl(f)]
        for d in recs:                               # V-pop needs Vietnamese letters (the top-up skipped the check)
            if d["region"] == "vpop" and not (VIET.search(d["artist"]["name"])
                                              or any(VIET.search(t["title"]) for t in d["tracks"])):
                d["region"] = "intl"

        # artists: Deezer id -> new-catalogue artist index
        self.art_dz, self.art_name, self.art_code, self.art_region, self.art_fans = [], [], [], [], []
        art_idx, genre_cnt = {}, []
        seen_tracks, seen_titles = set(), set()
        t_artist, t_dz, t_title, t_rank, t_cover, t_date, t_album, t_readable = ([] for _ in range(8))
        for d in recs:
            a = d["artist"]
            if a["id"] not in art_idx:
                art_idx[a["id"]] = len(self.art_dz)
                self.art_dz.append(a["id"])
                self.art_name.append(a["name"])
                self.art_code.append(-1 if d.get("catalog_code") is None else int(d["catalog_code"]))
                self.art_region.append(d["region"])
                self.art_fans.append(int(a.get("nb_fan") or 0))
                genre_cnt.append(np.zeros(len(COARSE_NAME), np.float32))
            k = art_idx[a["id"]]
            for al in d.get("albums") or []:
                g = COARSE_ID.get(al.get("genre_id"))
                if g is not None:
                    genre_cnt[k][g] += 1
            for r, x in enumerate(d.get("related") or [], 1):
                rel_edges.append((a["id"], x["id"], 1 - (r - 1) / N_RELATED))
            for t in d["tracks"]:
                key = (a["id"], _norm(t["title"]))
                if t["id"] in seen_tracks or key in seen_titles:
                    continue
                seen_tracks.add(t["id"]); seen_titles.add(key)
                t_artist.append(k); t_dz.append(t["id"]); t_title.append(t["title"])
                t_rank.append(int(t.get("rank") or 0)); t_cover.append(t.get("cover") or "")
                t_date.append(t.get("release_date") or ""); t_album.append(t.get("album_title") or "")
                t_readable.append(bool(t.get("readable", True)))
        self.art_code = np.asarray(self.art_code, np.int64)
        self.art_region = np.asarray(self.art_region, dtype=object)
        self.art_fans = np.asarray(self.art_fans, np.int64)
        self.n_art = len(self.art_dz)
        self.item_artist = np.asarray(t_artist, np.int64)
        self.track_dz = np.asarray(t_dz, np.int64)
        self.title = np.asarray(t_title, dtype=object)
        self.rank = np.asarray(t_rank, np.int64)
        self.cover, self.release, self.album = t_cover, t_date, t_album
        self.readable = np.asarray(t_readable, bool)
        self.n = len(self.track_dz)

        # genres: album genres; artists of the old catalogue also take their v2 genre row
        G = np.vstack(genre_cnt) if genre_cnt else np.zeros((0, len(COARSE_NAME)), np.float32)
        old = self.art_code >= 0
        G[old] += G_old[self.art_code[old]]
        n = np.linalg.norm(G, axis=1, keepdims=True)
        self.G = np.divide(G, n, out=np.zeros_like(G), where=n > 0)

        # one Deezer-artist space for the profile: new-catalogue artists, then old artists not in it
        self.dz_index = dict(art_idx)
        for code, dz in dz_of_old.items():
            if dz not in self.dz_index:
                self.dz_index[dz] = len(self.dz_index)
        self.old_to_space = np.full(n_artists, -1, np.int64)
        for code, dz in dz_of_old.items():
            if code < n_artists:
                self.old_to_space[code] = self.dz_index[dz]
        D = len(self.dz_index)
        best = {}
        for a, b, s in rel_edges:                       # symmetrise by max
            ia, ib = self.dz_index.get(a), self.dz_index.get(b)
            if ia is not None and ib is not None and ia != ib:
                key = (min(ia, ib), max(ia, ib))
                best[key] = max(best.get(key, 0.0), s)
        r = np.fromiter((k[0] for k in best), np.int64, len(best))
        c = np.fromiter((k[1] for k in best), np.int64, len(best))
        v = np.fromiter(best.values(), np.float32, len(best))
        S = sp.coo_matrix((np.r_[v, v], (np.r_[r, c], np.r_[c, r])), shape=(D, D))
        self.S = S.tocsr()
        self.D = D
        self.G_old = G_old

        # artist ids in the API: old artists keep their code; new-catalogue artists outside it get base + k
        self.api_artist = np.where(self.art_code >= 0, self.art_code, n_artists + np.arange(self.n_art))
        self.new_only = np.flatnonzero(self.art_code < 0)       # artists only in the new catalogue
        self.api_to_art = {int(n_artists + k): int(k) for k in self.new_only}
        self.code_to_art = {int(c): int(k) for k, c in enumerate(self.art_code) if c >= 0}

        # candidates and the popular list
        order = np.lexsort((-self.rank, self.item_artist))
        ok = self.readable[order]
        order = order[ok]
        first = np.r_[True, self.item_artist[order][1:] != self.item_artist[order][:-1]]
        pos = np.arange(len(order)) - np.maximum.accumulate(np.where(first, np.arange(len(order)), 0))
        self.cand = np.sort(order[pos < SHELF_PER_ARTIST])
        top1 = order[pos == 0]
        top1 = top1[np.lexsort((-self.rank[top1], -self.art_fans[self.item_artist[top1]]))]   # by artist fans
        # control list: most popular new songs taken in turn from each region (Deezer ranks lean to France,
        # a single global order would be mostly French rap); the same list for everyone
        by_region = [top1[self.art_region[self.item_artist[top1]] == r] for r in POPULAR_REGIONS]
        rr = [x[i] for i in range(max(map(len, by_region))) for x in by_region if i < len(x)]
        self.popular = np.asarray(rr, np.int64)
        self.logrank = np.log1p(self.rank).astype(np.float32)
        self._title_lc = np.array([fold(t) for t in self.title], dtype=str)
        self._artist_lc = np.array([fold(a) for a in self.art_name], dtype=str)
        self._text = np.char.add(np.char.add(self._title_lc, " "), self._artist_lc[self.item_artist])
        self.by_artist = defaultdict(list)
        for j in np.argsort(-self.rank, kind="stable"):
            self.by_artist[int(self.item_artist[j])].append(int(j))

    # ---------------------------------------------------------------- ids

    def is_new(self, song_id):
        return song_id >= self.base_item

    def local(self, song_id):
        return int(song_id) - self.base_item

    def song(self, j):
        a = int(self.item_artist[j])
        return {"song_id": self.base_item + int(j), "track": str(self.title[j]), "artist": self.art_name[a],
                "artist_id": int(self.api_artist[a]), "catalog": "new", "cover": self.cover[j],
                "release_date": self.release[j], "region": REGION_NAME.get(self.art_region[a], self.art_region[a])}

    # ---------------------------------------------------------------- profile and scores

    def profile(self, old_artists_hist, old_artists_session, new_session, new_artist_seeds=()):
        """P over the Deezer-artist space and a genre profile.
        old_artists_hist: old artist codes of history / seeds (one per listen); old_artists_session: old artist
        codes of the session; new_session: new-catalogue local song indices of the session;
        new_artist_seeds: new-catalogue artist indices chosen in the form."""
        P = np.zeros(self.D, np.float32)
        def add(space_idx, w):
            space_idx = np.asarray(space_idx, np.int64)
            space_idx = space_idx[space_idx >= 0]
            if len(space_idx):
                v = np.bincount(space_idx, minlength=self.D).astype(np.float32)
                P[:] += w * v / v.sum()
        hist = list(self.old_to_space[np.asarray(old_artists_hist, np.int64)]) if len(old_artists_hist) else []
        hist += [int(k) for k in new_artist_seeds]
        add(hist, 1.0)
        sess = list(self.old_to_space[np.asarray(old_artists_session, np.int64)]) if len(old_artists_session) else []
        sess += [int(self.item_artist[j]) for j in new_session]
        add(sess, SESSION_W)
        g = np.zeros(len(COARSE_NAME), np.float32)
        for codes, w in ((old_artists_hist, 1.0), (old_artists_session, SESSION_W)):
            if len(codes):
                g += w * self.G_old[np.asarray(codes, np.int64)].mean(axis=0)
        new_arts = [int(self.item_artist[j]) for j in new_session] + [int(k) for k in new_artist_seeds]
        if new_arts:
            g += SESSION_W * self.G[new_arts].mean(axis=0)
        n = np.linalg.norm(g)
        return P, (g / n if n > 0 else g)

    def scores(self, P, gprof, p):
        """Score of every new-catalogue song and the parts used for reasons."""
        Pn = P[:self.n_art]
        sim_mass = np.asarray(self.S[:self.n_art] @ P).ravel()
        mass = Pn + p["beta"] * sim_mass
        art = p["art_w"] * np.log(mass + p["art_eps"])
        gen = p["gen_w"] * (self.G @ gprof)
        s_art = (art + gen)[self.item_artist] + PRIOR_W * self.logrank
        return s_art, {"direct": Pn, "sim": sim_mass, "gen": gen}

    def reasons(self, j, P, parts, old_artist_name):
        a = int(self.item_artist[j])
        out = []
        if parts["direct"][a] > 0:
            out.append({"type": "artist", "text": f"Bài mới của {self.art_name[a]}, nghệ sĩ bạn đang nghe"})
        if parts["sim"][a] > 0:
            row = self.S.getrow(a)
            k = row.indices[int(np.argmax(row.data * P[row.indices]))]
            name = self._space_name(k, old_artist_name)
            if name and P[k] > 0:
                out.append({"type": "similar_artist", "text": f"{self.art_name[a]} giống {name}, nghệ sĩ bạn đang nghe"})
        if parts["gen"][a] > 0 and self.G[a].any():
            out.append({"type": "genre", "text": f"Cùng dòng nhạc {COARSE_NAME[int(np.argmax(self.G[a]))]} với các bài bạn nghe"})
        if not out:
            out.append({"type": "popular", "text": "Bài mới được nhiều người nghe trên Deezer"})
        return out[:3]

    def space_old_code(self, k):
        """Old-catalogue artist code of a profile-space index, or -1."""
        if k < self.n_art:
            return int(self.art_code[k])
        if not hasattr(self, "_space_old"):
            self._space_old = {int(s): c for c, s in enumerate(self.old_to_space) if s >= 0}
        return self._space_old.get(int(k), -1)

    def translate(self, art, n=3, usable=None, listeners=None):
        """Up to n old-catalogue artists for new-catalogue artist `art` (form seed translation, Q9): Deezer-similar
        artists first; if fewer than n, the most listened old artists of the closest genre.
        usable: bool per old artist code the old model can score and that has enough listeners."""
        row = self.S.getrow(int(art))
        out = []
        for j in row.indices[np.argsort(-row.data, kind="stable")]:
            c = self.space_old_code(j)
            if c >= 0 and (usable is None or usable[c]) and c not in out:
                out.append(c)
                if len(out) == n:
                    return out
        g = self.G[int(art)]
        if g.any() and listeners is not None:
            cos = self.G_old @ g
            ok = cos > 0.5 if usable is None else (cos > 0.5) & usable
            cand = np.flatnonzero(ok)
            cand = cand[np.lexsort((-listeners[cand], -np.round(cos[cand], 1)))]
            out += [int(c) for c in cand if int(c) not in out][:n - len(out)]
        return out

    def _space_name(self, k, old_artist_name):
        if k < self.n_art:
            return self.art_name[k]
        if not hasattr(self, "_space_old"):
            self._space_old = {int(s): c for c, s in enumerate(self.old_to_space) if s >= 0}
        c = self._space_old.get(int(k))
        return None if c is None else str(old_artist_name[c])

    # ---------------------------------------------------------------- shelf

    def picked_candidates(self, artists, per_artist=PICKED_PER_ARTIST):
        """Local indices of the per_artist most popular readable songs of each artist (new-catalogue artist
        indices). The tester's own picked artists get these on top of the SHELF_PER_ARTIST candidates: with only 2
        and the songs picked in the form excluded, an artist like aespa had none left."""
        out = []
        for a in artists:
            out += [j for j in self.by_artist.get(int(a), []) if self.readable[j]][:per_artist]
        return out

    def shelf(self, P, gprof, p, exclude, k, rng, old_artist_name, quota=None, extra=(), reserve=()):
        """Team-draft of the model list and the popular list. exclude: local song indices not to show.
        quota (pilot): fixed counts per list instead of the draft, e.g. {"model": 2, "popular": 1}; places a list
        cannot fill (every candidate shown or by an artist already taken) go to the model list.
        extra: more candidate songs (picked_candidates). reserve (pilot): artist indices the tester picked; the best
        song of one of them comes first in the model list, so 1 of the new places is a new song of a picked artist
        (with beta = 4 their similar artists otherwise outrank them)."""
        s, parts = self.scores(P, gprof, p)
        mask = np.zeros(self.n, bool)
        mask[self.cand] = True
        if len(extra):
            mask[np.asarray(list(extra), np.int64)] = True
        if len(exclude):
            mask[np.asarray(list(exclude), np.int64)] = False
        cand = np.flatnonzero(mask)
        order = cand[np.argsort(-s[cand], kind="stable")]
        model, seen = [], set()
        if len(reserve):
            mine = order[np.isin(self.item_artist[order], np.asarray(list(reserve), np.int64))]
            if len(mine):
                seen.add(int(self.item_artist[mine[0]])); model.append(int(mine[0]))
        for j in order:                                    # one song per artist
            a = int(self.item_artist[j])
            if a not in seen:
                seen.add(a); model.append(int(j))
                if len(model) >= 3 * k:
                    break
        popular = [int(j) for j in self.popular[:20 * k] if mask[j]][:3 * k]
        out, taken, ia, ib = [], set(), 0, 0
        lists = {"model": model, "popular": popular}
        if quota:                                          # model first, then popular, then model fills the rest
            plan = ["model"] * quota.get("model", 0) + ["popular"] * quota.get("popular", 0)
            plan = (plan + ["model"] * k)[:k]
            rounds = [(n,) for n in plan] + [("model",)] * k
        while len(out) < k and (ia < len(model) or ib < len(popular)):
            if quota:
                if not rounds:
                    break
                names = rounds.pop(0)
            else:
                names = ("model", "popular") if rng.random() < 0.5 else ("popular", "model")
            for name in names:
                if len(out) >= k:
                    break
                lst, i = lists[name], (ia if name == "model" else ib)
                while i < len(lst) and (lst[i] in taken or int(self.item_artist[lst[i]]) in
                                        {int(self.item_artist[x]) for x in taken}):
                    i += 1
                if i < len(lst):
                    j = lst[i]
                    taken.add(j)
                    reasons = (self.reasons(j, P, parts, old_artist_name) if name == "model" else
                               [{"type": "popular", "text": "Bài mới được nhiều người nghe trên Deezer"}])
                    out.append({**self.song(j), "list": name, "score": round(float(s[j]), 4),
                                "cold": True, "reasons": reasons})
                    i += 1
                if name == "model":
                    ia = i
                else:
                    ib = i
        for r, it in enumerate(out, 1):
            it["rank"] = r
        return out

    # ---------------------------------------------------------------- search

    def search_songs(self, q, limit):
        q = fold(q.strip())
        if not q:
            idx = self.popular[:limit]
        else:
            hit = np.flatnonzero(np.char.find(self._text, q) >= 0)
            starts = np.char.startswith(self._title_lc[hit], q)
            idx = hit[np.lexsort((-self.rank[hit], ~starts))][:limit]
        return [self.song(j) for j in idx]

    def search_artists(self, q, limit):
        """Artists only in the new catalogue (old-catalogue artists are found by the old search)."""
        q = fold(q.strip())
        pool = self.new_only
        if q:
            pool = pool[np.char.find(self._artist_lc[pool], q) >= 0]
            starts = np.char.startswith(self._artist_lc[pool], q)
            pool = pool[np.lexsort((-self.art_fans[pool], ~starts))]
        else:
            pool = pool[np.argsort(-self.art_fans[pool], kind="stable")]
        return [{"artist_id": int(self.api_artist[a]), "artist": self.art_name[a], "catalog": "new",
                 "fans": int(self.art_fans[a]),
                 "region": REGION_NAME.get(self.art_region[a], self.art_region[a]),
                 "top_tracks": [self.song(j) for j in self.by_artist[int(a)][:10]]} for a in pool[:limit]]


def stats():
    """Counts of the new catalogue for the report -> md/results/new_catalog_stats.json."""
    from collections import Counter

    from scripts.bench.data import ROOT
    from scripts.bench.hybrid import signals
    G = signals()["G"]["coarse"]
    nc = NewCatalog(382727, G.shape[0], np.array([""] * G.shape[0], dtype=object), G)
    tiers = {}
    for f in FILES:
        for d in _read_jsonl(f):
            tiers[d["artist"]["id"]] = d.get("tier") or "-"
    reg = nc.art_region[nc.item_artist]
    tier = np.array([tiers.get(nc.art_dz[a], "-") for a in nc.item_artist], dtype=object)
    years = Counter(str(r)[:4] for r in nc.release)
    out = {"songs": int(nc.n), "artists": int(nc.n_art), "artists_in_old_catalogue": int((nc.art_code >= 0).sum()),
           "readable_share": float(nc.readable.mean()), "shelf_candidates": int(len(nc.cand)),
           "songs_by_region": {r: int((reg == r).sum()) for r in REGION_NAME},
           "artists_by_region": {r: int((nc.art_region == r).sum()) for r in REGION_NAME},
           "songs_by_region_tier": {r: {t: int(((reg == r) & (tier == t)).sum()) for t in ("head", "mid", "tail")}
                                    for r in ("usuk", "kpop", "vpop", "intl")},
           "release_years": {y: years[y] for y in sorted(years)},
           "related_edges": int(nc.S.nnz // 2), "artists_with_genre": float((nc.G.sum(axis=1) > 0).mean())}
    path = ROOT / "md" / "results" / "new_catalog_stats.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    stats()
