"""v2 signals for the catalogue artists: similar artists (Deezer) and genres (dataset metadata + Deezer).

S        (n_artists × n_artists, csr)  sim(A, B) = 1 − (rank − 1)/20 from Deezer "related", symmetrised by max;
                                       catalogue names on the same Deezer artist get sim = 1.
G_coarse (n_artists × 20, float32)     Deezer genre taxonomy, rows L2-normalised (zero row = unknown).
G_fine   (n_artists × F, float32)      [coarse | dataset tags/genres], each block normalised (variant "fine").

Sources: dataset Metadata/top_50k_full_augmented_v2.csv (columns genre, tags) and
cache/deezer/catalog_artists.jsonl (scripts/external/deezer_fetch.py). Output: cache/v2_signals.npz.

Run:  .venv\\Scripts\\python -m scripts.bench.v2_signals
"""

import json
import pickle
import re
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
import scipy.sparse as sp

from .data import CACHE_DIR, ROOT

META_CSV = ROOT / "dataset" / "MMMR-Data-LLM" / "MMMR-Data-LLM" / "Metadata" / "top_50k_full_augmented_v2.csv"
DEEZER_FILE = CACHE_DIR / "deezer" / "catalog_artists.jsonl"
OUT_FILE = CACHE_DIR / "v2_signals.npz"
N_RELATED = 20

# Deezer top-level genres (GET /genre), "All" and "Kids" left out.
COARSE = [(132, "Pop"), (116, "Rap/Hip Hop"), (152, "Rock"), (113, "Dance"), (165, "R&B"), (85, "Alternative"),
          (106, "Electro"), (466, "Folk"), (144, "Reggae"), (129, "Jazz"), (98, "Classical"),
          (173, "Films/Games"), (464, "Metal"), (169, "Soul & Funk"), (2, "African Music"), (16, "Asian Music"),
          (153, "Blues"), (75, "Brazilian Music"), (81, "Indian Music"), (197, "Latin Music")]
COARSE_ID = {g: k for k, (g, _) in enumerate(COARSE)}
COARSE_NAME = [n for _, n in COARSE]

# Dataset genre/tag text → coarse genre. Metal and Alternative take precedence over plain Rock.
RULES = [
    ("Metal", r"metal|grindcore|deathcore"),
    ("Alternative", r"alternative|indie|punk|emo|grunge|hardcore|britpop|shoegaze|post.?rock|new.?wave|"
                    r"garage|lo.?fi|noise|experimental|math.?rock|screamo"),
    ("Rock", r"rock"),
    ("Rap/Hip Hop", r"hip.?hop|\brap\b|grime|gangsta"),
    ("Electro", r"electro|idm|techno|house|trance|ambient|downtempo|drum.?(and|n).?bass|dubstep|\bebm\b|"
                r"industrial|synth|chillout|chill.?out|trip.?hop|breakbeat|glitch|minimal|electronica|edm"),
    ("Dance", r"dance|disco|eurodance"),
    ("Pop", r"\bpop\b|pop_|_pop|synthpop|teen"),
    ("R&B", r"r.?n.?b|r&b|rhythm.?and.?blues|\brnb\b"),
    ("Soul & Funk", r"soul|funk|motown"),
    ("Folk", r"folk|singer.?songwriter|acoustic|country|americana|bluegrass"),
    ("Jazz", r"jazz|swing|lounge|big.?band"),
    ("Blues", r"blues"),
    ("Reggae", r"reggae|\bska\b|\bdub\b|dancehall"),
    ("Classical", r"classical|opera|baroque|orchestral|symphon|chamber|piano"),
    ("Films/Games", r"soundtrack|\bscore\b|video.?game|\bost\b|musical"),
    ("Latin Music", r"latin|salsa|reggaeton|tango|flamenco|spanish"),
    ("Brazilian Music", r"brazil|\bmpb\b|samba|bossa"),
    ("African Music", r"africa|afrobeat"),
    ("Indian Music", r"india|bollywood|bhangra"),
    ("Asian Music", r"j.?pop|k.?pop|j.?rock|c.?pop|mandopop|cantopop|anime|japanese|korean|chinese|visual.?kei"),
]
RULES = [(COARSE_NAME.index(n), re.compile(rx)) for n, rx in RULES]
I_METAL, I_ALT, I_ROCK = COARSE_NAME.index("Metal"), COARSE_NAME.index("Alternative"), COARSE_NAME.index("Rock")


def coarse_of(text):
    """Coarse genre indices of one genre/tag string."""
    t = str(text).lower().replace("_", " ")
    hit = {k for k, rx in RULES if rx.search(t)}
    if I_ROCK in hit and (I_METAL in hit or I_ALT in hit):
        hit.discard(I_ROCK)
    return hit


def _norm_rows(M):
    M = np.asarray(M, np.float32)
    n = np.linalg.norm(M, axis=1, keepdims=True)
    return np.divide(M, n, out=np.zeros_like(M), where=n > 0)


def _artist_codes(names):
    """lower-cased display name → artist code (the dataset's own artist key is the lower-cased name)."""
    out = defaultdict(list)
    for code, n in enumerate(names):
        out[str(n).strip().lower()].append(code)
    return out


def dataset_genres(names):
    """Per artist: coarse counts and fine (tag / genre value) counts from the top-50K metadata."""
    df = pd.read_csv(META_CSV, usecols=["artist_name", "genre", "tags"])
    codes = _artist_codes(names)
    NA = len(names)
    coarse = np.zeros((NA, len(COARSE)), np.float32)
    fine_terms = Counter()
    rows = []
    for a, g, tags in df.itertuples(index=False):
        cs = codes.get(str(a).strip().lower())
        if not cs:
            continue
        terms = []
        if isinstance(g, str) and g.strip():
            terms.append(("g:" + g.strip().lower(), 1.0))
        if isinstance(tags, str):
            terms += [("t:" + t.strip().lower(), 0.5) for t in tags.split(",") if t.strip()]
        for c in cs:
            rows.append((c, terms))
        fine_terms.update(t for t, _ in terms)
    vocab = [t for t, n in fine_terms.most_common() if n >= 20][:300]
    vid = {t: i for i, t in enumerate(vocab)}
    fine = np.zeros((NA, len(vocab)), np.float32)
    for c, terms in rows:
        for t, w in terms:
            for k in coarse_of(t[2:]):
                coarse[c, k] += w
            if t in vid:
                fine[c, vid[t]] += w
    return coarse, fine, vocab


def deezer_signals(names):
    """Deezer coarse genre counts per artist (albums, weighted 1 + log1p(fans)) and the similarity matrix."""
    NA = len(names)
    coarse = np.zeros((NA, len(COARSE)), np.float32)
    codes = _artist_codes(names)
    from scripts.external.deezer_fetch import norm
    by_norm = defaultdict(list)
    for code, n in enumerate(names):
        by_norm[norm(n)].append(code)
    recs = [json.loads(l) for l in DEEZER_FILE.read_text(encoding="utf-8").splitlines()] if DEEZER_FILE.exists() else []
    dz_of = {}
    for r in recs:
        if r["deezer"]:
            dz_of[r["code"]] = r["deezer"]["id"]
        for a in r["albums"]:
            k = COARSE_ID.get(a.get("genre_id"))
            if k is not None:
                coarse[r["code"], k] += 1.0 + np.log1p(a.get("fans") or 0)
    # Deezer id → catalogue codes: fetched artists, plus related names matched to any catalogue name.
    codes_of_dz = defaultdict(set)
    for c, d in dz_of.items():
        codes_of_dz[d].add(c)
    for r in recs:
        for x in r["related"]:
            for c in by_norm.get(norm(x["name"]), ()):
                codes_of_dz[x["id"]].add(c)
    rows, cols, vals = [], [], []
    for r in recs:
        a = r["code"]
        for rank, x in enumerate(r["related"][:N_RELATED], 1):
            for b in codes_of_dz.get(x["id"], ()):
                if b != a:
                    rows.append(a); cols.append(b); vals.append(1.0 - (rank - 1) / N_RELATED)
    for d, cs in codes_of_dz.items():           # spelling variants of one Deezer artist
        cs = sorted(c for c in cs if dz_of.get(c) == d)
        for i in cs:
            for j in cs:
                if i != j:
                    rows.append(i); cols.append(j); vals.append(1.0)
    S = sp.coo_matrix((np.asarray(vals, np.float32), (rows, cols)), shape=(NA, NA)).tocsr()
    S.sum_duplicates()
    S.data = np.minimum(S.data, 1.0)
    S = S.maximum(S.T).tocsr()
    groups = [sorted(c for c in cs if dz_of.get(c) == d) for d, cs in codes_of_dz.items()]
    groups = [g for g in groups if len(g) > 1]
    return coarse, S, dz_of, groups, len(recs)


def build(names=None):
    if names is None:
        with open(CACHE_DIR / "app_model.pkl", "rb") as f:
            names = pickle.load(f)["artist_name"]
    ds_coarse, fine, vocab = dataset_genres(names)
    dz_coarse, S, dz_of, groups, n_fetched = deezer_signals(names)
    G_coarse = _norm_rows(_norm_rows(ds_coarse) + _norm_rows(dz_coarse))
    G_fine = _norm_rows(np.hstack([G_coarse, _norm_rows(fine)]))
    dz_id = np.full(len(names), -1, np.int64)
    for c, d in dz_of.items():
        dz_id[c] = d
    np.savez_compressed(OUT_FILE, S_data=S.data, S_indices=S.indices, S_indptr=S.indptr, S_shape=S.shape,
                        G_coarse=G_coarse, G_fine=G_fine, deezer_id=dz_id,
                        coarse_names=np.array(COARSE_NAME), fine_vocab=np.array(vocab, dtype=object))
    stats = {"artists": len(names), "deezer_fetched": n_fetched, "deezer_matched": len(dz_of),
             "with_genre_dataset": int((ds_coarse.sum(1) > 0).sum()), "with_genre_deezer": int((dz_coarse.sum(1) > 0).sum()),
             "with_genre_any": int((G_coarse.sum(1) > 0).sum()), "with_related": int((np.diff(S.indptr) > 0).sum()),
             "S_nnz": int(S.nnz), "fine_vocab": len(vocab), "spelling_groups": len(groups)}
    return stats, groups


def load():
    z = np.load(OUT_FILE, allow_pickle=True)
    S = sp.csr_matrix((z["S_data"], z["S_indices"], z["S_indptr"]), shape=tuple(z["S_shape"]))
    return {"S": S, "G": {"coarse": z["G_coarse"], "fine": z["G_fine"]}, "deezer_id": z["deezer_id"],
            "coarse_names": list(z["coarse_names"])}


if __name__ == "__main__":
    stats, groups = build()
    with open(CACHE_DIR / "app_model.pkl", "rb") as f:
        m = pickle.load(f)
    names, al = m["artist_name"], m["artist_listeners"]
    plays = np.bincount(m["ev_artist"], minlength=len(names))
    z = load()
    has_g = z["G"]["coarse"].sum(1) > 0
    has_s = np.diff(z["S"].indptr) > 0
    stats["plays_with_genre"] = round(float(plays[has_g].sum() / plays.sum()), 4)
    stats["plays_with_related"] = round(float(plays[has_s].sum() / plays.sum()), 4)
    print(json.dumps(stats, indent=2, ensure_ascii=False))
    groups.sort(key=lambda g: -al[g].sum())
    (CACHE_DIR / "deezer" / "spelling_groups.txt").write_text(
        "\n".join(" | ".join(f"{names[c]} ({al[c]})" for c in g) for g in groups[:200]), encoding="utf-8")
