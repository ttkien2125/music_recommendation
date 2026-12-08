"""Online pilot (08/12): accent-insensitive search and the interleaving report for the shelf."""

import json

from scripts.app.interleave_report import analyse, listen_rows
from scripts.app.new_catalog import fold


def test_fold_removes_vietnamese_accents():
    assert fold("Sơn Tùng M-TP") == "son tung m-tp"
    assert fold("Đen Vâu") == "den vau"


def test_shelf_credit_and_listens(tmp_path):
    fb = [{"request_id": "r1", "song_id": 1, "tester": "t1", "list": "model", "action": "like"},
          {"request_id": "r2", "song_id": 3, "tester": "t1", "list": "popular", "action": "dislike"}]
    res = analyse(fb, ("model", "popular"))
    assert res["wins"] == {"model": 2, "popular": 0, "tie": 0}      # r2: popular got -1, so model wins
    imp = tmp_path / "imp.jsonl"
    imp.write_text(json.dumps({"request_id": "r3", "tester": "t2", "shelf": [
        {"song_id": 5, "list": "popular"}, {"song_id": 6, "list": "model"}]}) + "\n", encoding="utf-8")
    lis = tmp_path / "lis.jsonl"
    lis.write_text("\n".join(json.dumps(e) for e in [
        {"request_id": "r3", "song_id": 5, "event": "end", "seconds": 20, "tester": "t2"},
        {"request_id": "r3", "song_id": 6, "event": "end", "seconds": 5, "tester": "t2"}]) + "\n", encoding="utf-8")
    rows = listen_rows(fb, lis, imp)
    res = analyse(rows, ("model", "popular"))
    assert res["wins"]["popular"] == 1 and res["testers"] == 2       # 20 s listen = positive; 5 s does not count


def test_tester_register_and_login(tmp_path):
    import pytest
    from scripts.app.mock_server import ApiError
    from scripts.app.testers import Testers
    t = Testers(tmp_path / "testers.jsonl")
    assert t.register({"name": "  Minh  Anh "}) == {"tester": "Minh Anh", "created": True}
    with pytest.raises(ApiError) as e:
        t.register({"name": "minh ánh"})                     # same name up to accents, case and spaces
    assert e.value.status == 409
    for bad in ("a", "x" * 31, "__", "<b>"):
        with pytest.raises(ApiError) as e:
            t.register({"name": bad})
        assert e.value.status == 400
    assert t.login({"name": "MINH ANH"})["tester"] == "Minh Anh"
    with pytest.raises(ApiError) as e:
        t.login({"name": "ai đó"})
    assert e.value.status == 404
    again = Testers(tmp_path / "testers.jsonl")              # names survive a server restart
    assert again.login({"name": "minh anh"})["tester"] == "Minh Anh" and len(again) == 1


def test_tester_anonymous_ids(tmp_path):
    import pytest
    from scripts.app.mock_server import ApiError
    from scripts.app.testers import Testers
    t = Testers(tmp_path / "testers.jsonl")
    assert [t.register({})["tester"] for _ in range(2)] == ["tester_01", "tester_02"]
    assert t.register({"name": ""})["tester"] == "tester_03"
    t.register({"name": "Lan"})                              # a chosen name does not use up a number
    with pytest.raises(ApiError):
        t.register({"name": "tester_99"})                    # would collide with a future anonymous id
    assert Testers(tmp_path / "testers.jsonl").register({})["tester"] == "tester_04"   # numbering survives a restart


def test_mode_metrics_and_groups():
    from scripts.app.interleave_report import MAIN_MODES, mode_metrics, tester_groups
    imps = [{"request_id": "r1", "tester": "t1", "translated_seeds": None, "old_seed_artists": 3, "main": [
                {"song_id": 1, "list": "accurate", "known_artist": True},
                {"song_id": 2, "list": "explore", "known_artist": False},
                {"song_id": 3, "list": "balanced", "known_artist": False}]},
            {"request_id": "r2", "tester": "t2", "translated_seeds": {"Sơn Tùng": ["x"]}, "old_seed_artists": 0,
             "main": [{"song_id": 4, "list": "explore", "known_artist": False}]},
            {"request_id": "r3", "tester": "t3", "old_seed_artists": 1, "main": []},
            {"request_id": "r4", "tester": "t4", "main": []}]          # logged before the field existed
    fb = [{"request_id": "r1", "song_id": 2, "action": "dislike"}, {"request_id": "r1", "song_id": 2, "action": "like"},
          {"request_id": "r1", "song_id": 1, "action": "dislike"}]
    listens = [{"request_id": "r1", "song_id": 3, "event": "end", "seconds": 20},
               {"request_id": "r2", "song_id": 4, "event": "end", "seconds": 19}]
    m = mode_metrics(imps, fb, listens, "main", MAIN_MODES)
    assert m["explore"]["shown"] == 2 and m["explore"]["like_rate"] == 0.5          # last action counts
    assert m["explore"]["new_artist_liked"] == 1 and m["explore"]["new_artist_like_rate"] == 0.5
    assert m["accurate"]["dislike_rate"] == 1.0
    assert m["balanced"]["listen_rate"] == 1.0 and m["explore"]["listen_rate"] == 0.0   # 20 s counts, 19 s does not
    assert tester_groups(imps) == {"t1": "old_artists_2_plus", "t2": "old_artists_0", "t3": "old_artists_1",
                                   "t4": "unknown"}
    assert mode_metrics(imps, fb, listens, "main", MAIN_MODES, {"t2"})["explore"]["shown"] == 1


def test_by_round_groups_lists_by_session_length():
    from scripts.app.interleave_report import MAIN_MODES, by_round
    imps = [{"request_id": f"r{n}", "tester": "t1", "session": list(range(n)),
             "main": [{"song_id": 100 + n, "list": "accurate", "known_artist": True}]} for n in (0, 1, 12)]
    fb = [{"request_id": "r1", "song_id": 101, "action": "like"}]
    r = by_round(imps, fb, [], "main", MAIN_MODES)
    assert list(r) == ["0", "1", "9"]                       # 12 songs in the session count as 9
    assert r["1"]["accurate"]["like_rate"] == 1.0 and r["0"]["accurate"]["like_rate"] == 0.0


def test_blind_hides_source_clues_only_in_pilot_mode():
    from scripts.app.mock_server import blind
    item = lambda: {"song_id": 1, "track": "t", "artist": "a", "list": "explore", "reasons": [{"type": "similar_artist"}],
                    "known_artist": False, "discover": True, "score": 0.3}
    out = blind({"mode": "interleave", "items": [item()], "shelf": [item()]})
    assert out["items"][0] == out["shelf"][0] == {"song_id": 1, "track": "t", "artist": "a", "list": "explore"}
    assert "reasons" in blind({"mode": "balanced", "items": [item()]})["items"][0]      # demo keeps the reasons


def test_pilot_arms_are_balanced_in_blocks_and_kept(tmp_path):
    import random
    from scripts.app.testers import AB_ARMS as ARMS, Testers
    t = Testers(tmp_path / "testers.jsonl", rng=random.Random(0), arms=ARMS)
    names = [t.register({})["tester"] for _ in range(10)]
    arms = [t.arm(n) for n in names]
    for i in range(0, 10, 2):
        assert sorted(arms[i:i + 2]) == sorted(ARMS)            # each block of two has one of each arm
    assert "arm" not in t.register({})                         # the arm is never returned to the app
    again = Testers(tmp_path / "testers.jsonl")
    assert [again.arm(n) for n in names] == arms                # arms survive a restart


def test_ab_analysis_compares_testers_and_slots():
    from scripts.app.interleave_report import ab_analysis
    imps, fb = [], []
    for n, arm in enumerate(["balanced"] * 3 + ["explore"] * 3):
        rid = f"r{n}"
        imps.append({"request_id": rid, "tester": f"t{n}", "mode": arm, "pilot": True,
                     "main": [{"song_id": j, "list": arm, "known_artist": j < 5, "discover": j >= 8} for j in range(10)]})
        likes = 2 if arm == "balanced" else 6                    # explore testers like more
        fb += [{"request_id": rid, "song_id": j, "action": "like"} for j in range(10 - likes, 10)]
    r = ab_analysis(imps, fb, [], n_perm=2000)
    assert r["testers"] == {"balanced": 3, "explore": 3}
    assert abs(r["diff_explore_minus_balanced"] - 0.4) < 1e-9
    assert r["permutation_p"] < 0.2                             # 3 vs 3 testers: smallest possible p is 0.1
    assert r["slots"]["balanced"]["discover"]["like_rate"] == 1.0   # the 2 liked songs were places 8-9


def test_pilot_lists_are_shuffled_and_blinded():
    """Design "mix" (default): 5 main + 2 discover + 3 new, shuffled; blind() hides slot, list, flags and covers."""
    from collections import Counter
    from scripts.app import mock_server as m
    t = m._testers().register({})["tester"]
    assert m._testers().arm(t) == "mix"
    last_three_new = []
    for _ in range(8):
        out = m.recommend({"seeds": {"artist_ids": [29553]}, "mode": "pilot", "tester": t})
        assert [it["rank"] for it in out["items"]] == list(range(1, len(out["items"]) + 1))
        assert Counter(it["slot"] for it in out["items"]) == {"main": 5, "discover": 2, "new": 3}
        assert {it["list"] for it in out["items"] if it["slot"] == "new"} == {"model"}
        last_three_new.append(all(it["slot"] == "new" for it in out["items"][-3:]))
        shown = m.blind(out)
        assert shown["mode"] == "pilot"
        for f in ("discover", "slot", "list", "cover", "reasons", "known_artist"):
            assert not any(f in it for it in shown["items"]), f    # nothing tells the kind of place
    assert not all(last_three_new)                                 # new songs are not always at the end


def test_mix_analysis_pairs_places_inside_testers():
    """Design "mix": per-tester rates per kind of place, paired comparisons, songs picked with +, rounds."""
    from scripts.app.interleave_report import mix_analysis
    imps, fb, listens = [], [], []
    for t in range(4):
        session = []
        for rnd in range(2):
            rid = f"r{t}{rnd}"
            main = ([{"song_id": 100 * t + 10 * rnd + j, "slot": "main", "list": "main"} for j in range(5)]
                    + [{"song_id": 100 * t + 10 * rnd + 5 + j, "slot": "discover", "list": "discover"} for j in range(2)]
                    + [{"song_id": 100 * t + 10 * rnd + 7 + j, "slot": "new", "list": "model"}
                       for j in range(3)])
            imps.append({"request_id": rid, "tester": f"t{t}", "mode": "mix", "pilot": True,
                         "session": list(session), "main": main})
            for it in main:                       # new songs liked, main songs half liked, discover disliked
                like = it["slot"] == "new" or (it["slot"] == "main" and it["song_id"] % 2 == 0)
                fb.append({"request_id": rid, "song_id": it["song_id"], "action": "like" if like else "dislike"})
            listens.append({"request_id": rid, "song_id": main[7]["song_id"], "event": "end", "seconds": 25})
            session.append(main[7]["song_id"])    # + on the first new song
    # t0 reloads mid-round: a third list rated only 2 songs (abandoned, must not dilute the rates)
    imps.append({"request_id": "r0x", "tester": "t0", "mode": "mix", "pilot": True, "session": [7, 17],
                 "main": [{"song_id": 900 + j, "slot": "main", "list": "main"} for j in range(10)]})
    fb += [{"request_id": "r0x", "song_id": 900, "action": "dislike"}, {"request_id": "r0x", "song_id": 901,
                                                                       "action": "dislike"},
           {"request_id": "r0x", "song_id": 900, "action": "like"}]       # changed its mind: last action wins
    # t9 opened the app and left without rating: not a tester of the analysis
    imps.append({"request_id": "r9", "tester": "t9", "mode": "mix", "pilot": True, "session": [],
                 "main": [{"song_id": 990 + j, "slot": "main", "list": "main"} for j in range(10)]})
    # an old 2 + 1 draft list with a popular new song is skipped
    imps.append({"request_id": "rold", "tester": "t1", "mode": "mix", "pilot": True, "session": [],
                 "main": [{"song_id": 980, "slot": "new", "list": "popular"}]})
    fb.append({"request_id": "rold", "song_id": 980, "action": "like"})
    r = mix_analysis(imps, fb, listens)
    assert r["testers"] == 4 and r["lists"] == 9
    assert r["per_tester"]["t0"]["main"]["shown"] == 10 + 2 and r["per_tester"]["t0"]["main"]["like"] == 6 + 1
    assert r["totals"]["new"]["shown"] == 24 and r["totals"]["new"]["like_rate"] == 1.0
    assert r["totals"]["discover"]["like_rate"] == 0.0
    assert r["totals"]["new_model"]["chosen"] == 5       # list 1 of each tester led to list 2; t0 also picked on list 2
    assert r["totals"]["new_model"]["listened"] == 8
    cmp_ = r["comparisons"]["like_rate"]
    assert cmp_["main_vs_new"]["testers"] == 4 and cmp_["main_vs_new"]["diff_b_minus_a"] > 0
    assert cmp_["main_vs_discover"]["diff_b_minus_a"] < 0 and cmp_["main_vs_discover"]["a_higher"] == 4
    assert r["rounds_completed"]["per_tester"] == {f"t{t}": 2 for t in range(4)}   # lists rated 10/10, incl. the last


def test_pilot_never_repeats_songs_shown_to_the_tester(tmp_path, monkeypatch):
    import scripts.app.api_server as api
    log = tmp_path / "online_impressions.jsonl"
    rows = [{"tester": "tester_01", "pilot": True, "main": [{"song_id": 1}, {"song_id": 2}], "shelf": []},
            {"tester": "tester_01", "pilot": False, "main": [{"song_id": 3}], "shelf": []},        # normal use
            {"tester": "tester_02", "pilot": True, "main": [{"song_id": 4}], "shelf": []},
            {"tester": "tester_01", "pilot": True, "main": [{"song_id": 2}], "shelf": [{"song_id": 5}]}]
    log.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    monkeypatch.setattr(api, "IMPRESSION_LOG", log)
    assert api.shown_before("tester_01") == [1, 2, 5]
    assert api.shown_before("tester_03") == [] and api.shown_before(None) == []


def test_session_song_of_new_only_artist_is_translated_for_the_old_model(monkeypatch):
    """A + on a new song whose artist is not in the old catalogue must reach the old model (closest old artists);
    a new song of an old artist goes through its real artist instead (new_song_old_artists)."""
    import numpy as np
    import scripts.app.api_server as api

    class NC:
        item_artist = np.array([0, 0, 1])          # songs 0, 1: new-only artist 0; song 2: artist 1, old code 7
        art_code = np.array([-1, 7])
        art_region = np.array(["usuk", "A"])
        calls = []

        def translate(self, a, n, usable, listeners):
            self.calls.append(a)
            return [3, 4, 5][:n]

    class REC:
        n_artists = 10
        art_has = np.ones(10, bool)
        artist_listeners = np.full(10, 100)

    monkeypatch.setattr(api, "NC", NC())
    monkeypatch.setattr(api, "REC", REC())
    assert api.session_translations([0, 1, 2]) == {0: [3, 4, 5]}
    assert NC.calls == [0]                          # one translation per artist, not per song
    assert api.new_song_old_artists([0, 1, 2]).tolist() == [7]


def test_kpop_artists_translate_to_old_kpop_not_genre_neighbours(monkeypatch):
    """Deezer's "Asian Music" mixes J-pop and K-pop and old K-pop artists have few listeners: a K-pop artist only in
    the new catalogue goes to the old catalogue's 2000s K-pop (exact names, most listened first), others as before."""
    import numpy as np
    import scripts.app.api_server as api

    class NC:
        art_region = np.array(["kpop", "usuk"])

        def translate(self, a, n, usable, listeners):
            return [9]

    class REC:
        n_artists = 6
        artist_name = np.array(["Bôa", "Boa", "Bigbang", "Se7En", "이효리", "Muse"])
        art_has = np.array([True, True, True, True, True, True])
        artist_listeners = np.array([17, 18, 14, 2, 3, 400])
        item_artist = np.array([1, 1, 3, 3, 3, 4])
        n_items = 6

    monkeypatch.setattr(api, "NC", NC())
    monkeypatch.setattr(api, "REC", REC())
    monkeypatch.setattr(api, "KPOP_CODES", api.kpop_codes())
    assert api.KPOP_CODES == [1, 4, 3]              # Boa, 이효리, Se7En; not the British Bôa or the Norwegian Bigbang
    assert api.translate_old(0) == [1, 4, 3]
    assert api.translate_old(1) == [9]


def test_paired_sign_flip_is_exact_for_few_testers():
    from scripts.app.interleave_report import paired
    r = paired({"a": 0.0, "b": 0.0, "c": 0.0}, {"a": 0.2, "b": 0.3, "c": 0.1})
    assert r["permutation_p"] == 0.25          # 2 of the 8 sign patterns are as extreme as all-positive
