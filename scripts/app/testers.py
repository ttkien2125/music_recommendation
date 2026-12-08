"""Pilot testers (POST /api/register, /api/login): to tell testers apart and to give each one a pilot arm.

Everyone opens the same link. On the first visit the app calls register with no name and gets the next anonymous
id (tester_01, tester_02, ...), which it keeps in the browser. A tester may also pick a name instead.
No password and nothing else is stored. Two names are the same tester when they match ignoring accents, case and
extra spaces ("Minh Anh" = "minh  ánh"). The real API keeps the names in a JSON-lines file so they survive a
restart; the mock server keeps them in memory.

Pilot design (08/12, later the same day): every tester gets the same design "mix", one list of 10 = 5 songs of the
main model + 2 of artists the tester does not know + 3 new-catalogue songs, shuffled (scripts/app/api_server.py, MIX).
It replaced the first plan, an A/B test of "balanced" (7 + 3) vs "explore" (2 + 8): with about 30 testers, 15 per
arm only detect very large differences, while comparisons inside each tester's own lists are paired. The A/B code
is kept: Testers(arms=("balanced", "explore")) draws arms in blocks of two (block randomisation), and rows written
with an arm keep it. The design is kept on the server only: register and login do not return it.
"""

import json
import random
import re
import time
import zlib

from scripts.app.mock_server import ApiError
from scripts.app.new_catalog import fold

NAME = re.compile(r"[\w .\-]{2,30}")
AUTO = re.compile(r"tester_(\d+)")      # anonymous ids given by the server
ARMS = ("mix",)                         # every tester: the 5 + 2 + 3 design
AB_ARMS = ("balanced", "explore")       # the earlier A/B plan


def key(name):
    return " ".join(fold(name).split())


def _name(body):
    name = body.get("name") if isinstance(body, dict) else None
    return " ".join(name.split()) if isinstance(name, str) else ""


class Testers:
    def __init__(self, path=None, rng=None, arms=ARMS):
        self.path, self.names, self.arms = path, {}, {}     # folded name -> name as registered / arm
        self.rng, self.block, self.arm_set = rng or random.SystemRandom(), [], tuple(arms)
        if path is not None and path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:     # a line cut by a crash mid-write
                        continue
                    k = key(row["tester"])
                    self.names[k] = row["tester"]
                    # rows written before arms existed get a fixed arm from the name
                    self.arms[k] = row.get("arm") or self.arm_set[zlib.crc32(k.encode("utf-8")) % len(self.arm_set)]

    def __len__(self):
        return len(self.names)

    def next_auto(self):
        used = [int(m.group(1)) for n in self.names if (m := AUTO.fullmatch(n))]
        return f"tester_{max(used, default=0) + 1:02d}"

    def _draw_arm(self):
        if not self.block:
            self.block = list(self.arm_set)
            self.rng.shuffle(self.block)
        return self.block.pop()

    def register(self, body):
        """No name (or an empty one): the next anonymous id. Not thread-safe: the caller holds a lock."""
        name = _name(body)
        if not name:
            name = self.next_auto()
        elif AUTO.fullmatch(key(name)):
            raise ApiError(400, "INVALID_INPUT", "Tên dạng 'tester_số' dành cho mã tự cấp; hãy chọn tên khác")
        if not NAME.fullmatch(name) or not re.search(r"[^\W_]", name):
            raise ApiError(400, "INVALID_INPUT", "Tên dài 2–30 ký tự, gồm chữ, số, dấu cách, '.', '_' hoặc '-'")
        k = key(name)
        if k in self.names:
            raise ApiError(409, "NAME_TAKEN", f"Tên '{self.names[k]}' đã có người dùng. Nếu đó là bạn, hãy đăng nhập")
        self.names[k], self.arms[k] = name, self._draw_arm()
        if self.path is not None:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"tester": name, "arm": self.arms[k],
                                     "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")}, ensure_ascii=False) + "\n")
        return {"tester": name, "created": True}

    def login(self, body):
        k = key(_name(body))
        if k not in self.names:
            raise ApiError(404, "TESTER_NOT_FOUND", "Chưa có tên này. Hãy tạo tên mới")
        return {"tester": self.names[k], "created": False}

    def arm(self, tester):
        k = key(tester) if isinstance(tester, str) else ""
        if k not in self.arms:
            raise ApiError(400, "TESTER_NOT_FOUND", "Chế độ 'pilot' cần 'tester' đã đăng ký (POST /api/register)")
        return self.arms[k]


# End-of-pilot questionnaire (POST /api/survey): 4 items on a 1–5 agreement scale, short form of ResQue
# (Pu, Chen & Hu 2011, a user-centric evaluation framework for recommenders): overall satisfaction, perceived
# accuracy, discovery (novelty the tester liked) and intention to use. Shown once when the tester ends the pilot
# ("Kết thúc" or 10 rounds); a skip is logged too. Descriptive measure M7 of the report (5.13).
SURVEY_ITEMS = ("satisfaction", "accuracy", "discovery", "intention")
MAX_COMMENT = 1000


def check_survey(body):
    """The row to log for a questionnaire body, or ApiError 400. `answers`: every item an integer 1–5, unless
    `skipped` is true; `comment`: optional text (cut to MAX_COMMENT); `rounds`: optional rounds done."""
    tester = body.get("tester")
    if not isinstance(tester, str) or not tester.strip():
        raise ApiError(400, "INVALID_INPUT", "Thiếu 'tester'")
    row = {"tester": tester, "skipped": body.get("skipped") is True}
    if not row["skipped"]:
        ans = body.get("answers")
        if not isinstance(ans, dict) or any(not isinstance(ans.get(k), int) or isinstance(ans.get(k), bool)
                                            or not 1 <= ans[k] <= 5 for k in SURVEY_ITEMS):
            raise ApiError(400, "INVALID_INPUT", "'answers' cần đủ " + ", ".join(SURVEY_ITEMS) + " (số nguyên 1–5)")
        row["answers"] = {k: ans[k] for k in SURVEY_ITEMS}
    comment = body.get("comment")
    if isinstance(comment, str) and comment.strip():
        row["comment"] = comment.strip()[:MAX_COMMENT]
    if isinstance(body.get("rounds"), int) and not isinstance(body["rounds"], bool) and 0 <= body["rounds"] <= 100:
        row["rounds"] = body["rounds"]
    row["received_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    return row
