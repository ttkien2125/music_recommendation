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


def test_preregistered_reading_rules():
    """Reading fixed before the pilot data: significant either way, "small" only with a narrow CI and enough testers,
    otherwise inconclusive (never "no difference")."""
    from scripts.app.interleave_report import reading
    base = {"testers": 12, "diff_b_minus_a": -0.2, "permutation_p": 0.01, "diff_ci95_bootstrap_testers": [-0.3, -0.1]}
    assert reading(base) == "a_higher"
    assert reading({**base, "diff_b_minus_a": 0.2, "diff_ci95_bootstrap_testers": [0.1, 0.3]}) == "b_higher"
    assert reading({**base, "permutation_p": 0.4, "diff_ci95_bootstrap_testers": [-0.08, 0.06]}) == "small"
    assert reading({**base, "permutation_p": 0.4, "diff_ci95_bootstrap_testers": [-0.15, 0.06]}) == "inconclusive"
    assert reading({**base, "testers": 6, "permutation_p": 0.4,
                    "diff_ci95_bootstrap_testers": [-0.05, 0.05]}) == "inconclusive"     # too few for "small"
    assert reading({"testers": 1}) == "no_data" and reading(None) == "no_data"


def test_mix_analysis_first_list_preview_filter_and_liked_unheard():
    from scripts.app.interleave_report import mix_analysis
    imps = [{"request_id": "r0", "tester": "t1", "mode": "mix", "session": [],
             "main": [{"song_id": 1, "slot": "main"}, {"song_id": 2, "slot": "discover"}]},
            {"request_id": "r1", "tester": "t1", "mode": "mix", "session": [1],
             "main": [{"song_id": 3, "slot": "main"}, {"song_id": 4, "slot": "discover"}]}]
    fb = [{"request_id": "r0", "song_id": 1, "action": "like"}, {"request_id": "r0", "song_id": 2, "action": "dislike"},
          {"request_id": "r1", "song_id": 3, "action": "dislike"}, {"request_id": "r1", "song_id": 4, "action": "like"}]
    listens = [{"request_id": "r1", "song_id": 4, "event": "end", "seconds": 25}]
    first = mix_analysis(imps, fb, listens, which="first")
    assert first["totals"]["main"]["like_rate"] == 1.0 and first["totals"]["discover"]["shown"] == 1
    assert first["totals"]["main"]["chosen"] == 1           # the pick is still found in the later list
    later = mix_analysis(imps, fb, listens, which="later")
    assert later["totals"]["main"]["like_rate"] == 0.0 and later["lists"] == 1
    allm = mix_analysis(imps, fb, listens)
    assert allm["totals"]["main"]["liked_unheard_share"] == 1.0       # liked song 1 without listening
    assert allm["totals"]["discover"]["liked_unheard_share"] == 0.0   # song 4 heard 25 s before the like
    only = mix_analysis(imps, fb, listens, songs={1, 4})
    assert only["totals"]["main"]["shown"] == 1 and only["totals"]["discover"]["shown"] == 1


def test_report_excludes_team_codes_and_writes_the_preregistered_blocks(tmp_path, monkeypatch):
    import sys
    import scripts.app.interleave_report as ir
    imps, fb, prev = [], [], []
    for t in range(10):
        tester = f"tester_{t:02d}"
        for r in range(2):
            rid = f"{tester}_{r}"
            items = ([{"song_id": 1000 * t + 10 * r + i, "slot": "main"} for i in range(5)]
                     + [{"song_id": 1000 * t + 10 * r + 5 + i, "slot": "discover"} for i in range(2)]
                     + [{"song_id": 1000 * t + 10 * r + 7 + i, "slot": "new", "list": "model",
                         "known_artist": i == 0} for i in range(3)])
            sess = [] if r == 0 else [1000 * t + 7]
            imps.append({"request_id": rid, "tester": tester, "mode": "mix", "pilot": True, "session": sess,
                         "old_seed_artists": 0 if t == 9 else 1, "main": items})
            for it in items:
                like = it["slot"] == "main" or (it["slot"] == "new" and it["song_id"] % 2 == 0)
                fb.append({"request_id": rid, "song_id": it["song_id"], "tester": tester,
                           "action": "like" if like else "dislike"})
                prev.append({"song_id": it["song_id"], "preview": it["slot"] != "discover" or r == 0})
    write = lambda name, rows: (tmp_path / name).write_text(
        "".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")
    write("online_impressions.jsonl", imps)
    write("online_feedback.jsonl", fb)
    write("online_preview.jsonl", prev)
    (tmp_path / "online_exclude.txt").write_text("tester_00   # nhóm thử link\n", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "online_feedback.jsonl")])
    monkeypatch.setattr(ir, "print", lambda *a, **k: None, raising=False)
    ir.main()
    res = json.loads((tmp_path / "online_interleave.json").read_text(encoding="utf-8"))
    assert res["excluded_testers"] == ["tester_00"] and res["mix"]["testers"] == 9
    p = res["primary"]
    assert p["pair"] == "main_vs_discover" and p["result"]["testers"] == 8          # tester_09 has 0 old artists
    assert p["result"]["diff_b_minus_a"] == -1.0 and p["reading"] == "a_higher"    # main liked, discover not
    assert res["robustness"]["first_list"]["main_vs_discover"]["result"]["testers"] == 8
    assert res["robustness"]["all_testers"]["main_vs_discover"]["result"]["testers"] == 9
    # discover songs of later lists have no preview: only the first lists' discover songs stay
    assert res["robustness"]["preview_ok"]["main_vs_discover"]["result"]["testers"] == 8
    assert set(res["descriptive"]["first_vs_later"]) == {"main", "discover", "new"}
    assert res["descriptive"]["known_vs_unknown_new"]["result"]["testers"] == 8


def test_h1_robustness_asks_for_the_same_direction_not_significance():
    from scripts.app.interleave_report import disagreeing
    r = lambda diff, reading, n=10: {"result": {"testers": n, "diff_b_minus_a": diff}, "reading": reading}
    main = {"reading": "a_higher"}
    assert disagreeing(main, {"a": r(-0.14, "inconclusive"), "b": r(-0.25, "a_higher")}) == []   # same sign is enough
    assert disagreeing(main, {"a": r(0.05, "inconclusive"), "c": r(-0.2, "a_higher")}) == ["a"]   # other sign
    assert disagreeing(main, {"a": r(-0.1, "a_higher", 0)}) == ["a"]                             # no data
    assert disagreeing({"reading": "small"}, {"a": r(0.02, "inconclusive"), "b": r(0.3, "b_higher")}) == ["b"]
    assert disagreeing({"reading": "inconclusive"}, {"a": r(-0.2, "a_higher")}) is None


def test_survey_body_is_checked():
    import pytest
    from scripts.app.mock_server import ApiError
    from scripts.app.testers import check_survey
    ok = {"tester": "tester_01", "answers": {"satisfaction": 4, "accuracy": 5, "discovery": 2, "intention": 3},
          "comment": "  hay  " + "x" * 2000, "rounds": 7}
    row = check_survey(ok)
    assert row["answers"] == ok["answers"] and row["skipped"] is False and row["rounds"] == 7
    assert row["comment"].startswith("hay") and len(row["comment"]) == 1000
    assert check_survey({"tester": "tester_01", "skipped": True})["skipped"] is True
    for bad in ({**ok, "answers": {**ok["answers"], "accuracy": 6}}, {**ok, "answers": {"satisfaction": 4}},
                {**ok, "answers": {**ok["answers"], "intention": True}}, {**ok, "tester": ""}, {"answers": ok["answers"]}):
        with pytest.raises(ApiError):
            check_survey(bad)


def test_survey_summary_items_groups_and_correlation():
    from scripts.app.interleave_report import survey_summary
    ans = lambda s: {"satisfaction": s, "accuracy": 4, "discovery": s, "intention": 5}
    rows = [{"tester": "t1", "answers": ans(1)}, {"tester": "t1", "answers": ans(2)},     # the last row counts
            {"tester": "t2", "answers": ans(3)}, {"tester": "t3", "answers": ans(4)},
            {"tester": "t4", "answers": ans(5)}, {"tester": "t5", "answers": ans(5), "comment": "ok"},
            {"tester": "t6", "skipped": True}]
    per = {t: {"main": {"shown": 10, "like": n}, "discover": {"shown": 0, "like": 0}, "new": {"shown": 0, "like": 0}}
           for t, n in (("t1", 1), ("t2", 3), ("t3", 5), ("t4", 7), ("t5", 9))}
    groups = {"t1": "old_artists_0", "t2": "old_artists_1", "t3": "old_artists_2_plus", "t4": "old_artists_1",
              "t5": "old_artists_0"}
    s = survey_summary(rows, per, groups)
    assert s["answered"] == 5 and s["skipped"] == 1 and s["comments"] == ["ok"]
    sat = s["items"]["satisfaction"]
    assert sat["dist"] == {"1": 0, "2": 1, "3": 1, "4": 1, "5": 2} and sat["mean"] == 3.8 and sat["agree_share"] == 0.6
    assert s["by_group"]["old_artists_1_plus"] == {"n": 3, "satisfaction_mean": 4.0}
    assert s["satisfaction_vs_like_rate"]["testers"] == 5 and s["satisfaction_vs_like_rate"]["spearman_rho"] > 0.9


def test_survey_endpoint_logs_registered_testers_only(tmp_path, monkeypatch):
    import threading
    import urllib.error
    import urllib.request
    from http.server import ThreadingHTTPServer
    import scripts.app.api_server as api
    from scripts.app.testers import Testers
    monkeypatch.setattr(api, "TESTERS", Testers(tmp_path / "testers.jsonl"))
    monkeypatch.setattr(api, "SURVEY_LOG", tmp_path / "online_survey.jsonl")
    code = api.TESTERS.register({})["tester"]
    srv = ThreadingHTTPServer(("127.0.0.1", 0), api.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    def post(body):
        req = urllib.request.Request(f"http://127.0.0.1:{srv.server_port}/api/survey", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())
    try:
        good = {"tester": code, "answers": {"satisfaction": 4, "accuracy": 4, "discovery": 3, "intention": 5}}
        assert post(good) == (200, {"ok": True})
        assert post({**good, "tester": "tester_99"})[1]["error"]["code"] == "TESTER_NOT_FOUND"
        assert post({**good, "answers": {"satisfaction": 9}})[0] == 400
    finally:
        srv.shutdown()
    rows = [json.loads(l) for l in (tmp_path / "online_survey.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1 and rows[0]["tester"] == code and rows[0]["answers"]["intention"] == 5


def test_listening_summary_played_and_liked_without_playing():
    from scripts.app.interleave_report import listening_summary
    imps = [{"request_id": "r0", "tester": "t1", "mode": "mix",
             "main": [{"song_id": 1, "slot": "main"}, {"song_id": 2, "slot": "main"}, {"song_id": 3, "slot": "new"},
                      {"song_id": 4, "slot": "discover"}]}]
    fb = [{"request_id": "r0", "song_id": s, "action": a} for s, a in ((1, "like"), (2, "like"), (3, "like"))]
    listens = [{"request_id": "r0", "song_id": 1, "event": "play"},
               {"request_id": "r0", "song_id": 1, "event": "end", "seconds": 3},
               {"request_id": "r0", "song_id": 1, "event": "end", "seconds": 25},
               {"request_id": "r0", "song_id": 4, "event": "play"}]          # song 4 never rated: not counted
    out = listening_summary(imps, fb, listens)
    assert out["main"]["rated"] == 2 and out["main"]["played_rate"] == 0.5
    assert out["main"]["liked_unplayed_share"] == 0.5 and out["main"]["median_seconds"] == 25
    assert out["new"]["played_rate"] == 0.0 and out["new"]["liked_unplayed_share"] == 1.0
    assert out["discover"]["rated"] == 0 and out["discover"]["played_rate"] is None
    assert out["seconds"]["plays"] == 1 and out["seconds"]["at_least_20_share"] == 1.0


def test_first_interaction_order_ties_and_jump():
    from scripts.app.interleave_report import first_interaction
    items = [{"song_id": 1, "slot": "main", "rank": 1}, {"song_id": 2, "slot": "main", "rank": 2},
             {"song_id": 3, "slot": "new", "rank": 3}, {"song_id": 4, "slot": "discover", "rank": 4}]
    imps = [{"request_id": r, "tester": "t1", "mode": "mix", "main": items} for r in ("a", "b", "c", "d")]
    fb = [{"request_id": "a", "song_id": 1, "action": "like", "received_at": "T10"},     # rank 1, rating first
          {"request_id": "b", "song_id": 2, "action": "like", "received_at": "T20"},
          {"request_id": "c", "song_id": 1, "action": "like", "received_at": "T30"},     # same second as a play
          {"request_id": "d", "song_id": 4, "action": "dislike", "received_at": "T40"}]  # same second, same song
    ls = [{"request_id": "a", "song_id": 2, "event": "play", "received_at": "T11"},
          {"request_id": "b", "song_id": 3, "event": "play", "received_at": "T15"},      # b: the play comes first
          {"request_id": "c", "song_id": 3, "event": "play", "received_at": "T30"},
          {"request_id": "d", "song_id": 4, "event": "play", "received_at": "T40"}]
    out = first_interaction(imps, fb, ls)
    assert out["ambiguous_excluded"] == 1 and out["lists"] == 3
    assert out["first_action"] == {"like": 1, "play": 1, "same_second": 1}
    assert out["first_at_rank1_share"] == 1 / 3
    s = out["all"]["slots"]
    assert (s["main"]["first"], s["new"]["first"], s["discover"]["first"]) == (1, 1, 1)
    assert abs(s["main"]["expected_share"] - 0.5) < 1e-9
    j = out["jump"]
    assert j["lists"] == 2 and j["slots"]["new"]["first"] == 1 and j["slots"]["discover"]["first"] == 1
    assert abs(j["slots"]["new"]["expected_share"] - 1 / 3) < 1e-9     # rank-1 (main) left out: 1 of 3 places


def test_until_cuts_every_log_at_the_cutoff(tmp_path, monkeypatch):
    import scripts.app.interleave_report as ir
    p = tmp_path / "x.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in (
        {"received_at": "2026-12-08T21:00:00"}, {"at": "2026-12-08T21:20:05"},
        {"created_at": "2026-12-08T21:20:06"}, {"no_time": 1})), encoding="utf-8")
    assert len(ir._jsonl(p)) == 4
    monkeypatch.setattr(ir, "UNTIL", "2026-12-08T21:20:05")
    assert ir._jsonl(p) == [{"received_at": "2026-12-08T21:00:00"}, {"at": "2026-12-08T21:20:05"}, {"no_time": 1}]


def test_online_conclusion_reads_h1_and_groups():
    from scripts.v2_report import online_conclusion, _pp
    cmp_ = lambda d, p: {"testers": 18, "diff_b_minus_a": d, "permutation_p": p, "a_higher": 9, "b_higher": 5,
                         "equal": 4, "mean_a": 0.61, "mean_b": 0.54, "diff_ci95_bootstrap_testers": [-0.19, 0.06]}
    oi = {"cutoff": "2026-12-08T21:20:05",
          "primary": {"reading": "inconclusive", "result": cmp_(-0.065, 0.32), "disagreeing_subsets": []},
          "robustness": {"all_testers": {"main_vs_discover": {"reading": "small"}}},
          "descriptive": {"main_vs_new": {"reading": "inconclusive", "result": cmp_(0.09, 0.19)},
                          "known_vs_unknown_new": {"result": cmp_(0.157, 0.04)}},
          "groups": {"old_artists_0": {"mix": {"comparisons": {"like_rate": {"main_vs_new": cmp_(0.348, 0.0002)}}}}}}
    text = online_conclusion(oi)
    assert "21:20 ngày 08/12" in text and "chưa đủ bằng chứng" in text and "6,0 điểm" in text
    assert "mọi người thử: khác biệt nhỏ" in text and "p < 0,001" in text and "chưa xác định được chiều khác biệt" in text
    assert _pp(0.0004) == "p < 0,001" and _pp(0.1234) == "p = 0,123"
    assert online_conclusion({}) == ""


def test_build_latex_splits_chapters_and_breaks_identifiers():
    import re
    from scripts.build_latex import chapters, _breakable, tables
    md = "note\n\n## 1. Intro\ntext\n## 2. Data\nmore\n## Phụ lục A — X\nend\n"
    parts = chapters(md)
    assert [n for n, _ in parts] == ["chuong01", "chuong02", "phuluc_a"]
    assert parts[0][1].startswith("## 1. Intro\n\nnote\n")
    out = re.sub(r"\\texttt\{((?:[^{}]|\{[^{}]*\})*)\}", _breakable, r"\texttt{md/results/a\_b.json}")
    assert out == r"\texttt{md/\allowbreak{}results/\allowbreak{}a\_\allowbreak{}b.\allowbreak{}json}"
    wide = ["| a | b |", "| --- | --- |", "| x | " + "y" * 100 + " |"]
    sep = tables(wide)[1]
    assert sep.count("-", sep.index("|", 1)) > 3 * sep[:sep.index("|", 1)].count("-")
