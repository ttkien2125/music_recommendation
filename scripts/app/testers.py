"""Pilot testers (POST /api/register, /api/login): to tell testers apart and to give each one a pilot arm.

Everyone opens the same link. On the first visit the app calls register with no name and gets the next anonymous
id (tester_01, tester_02, ...), which it keeps in the browser. A tester may also pick a name instead.
No password and nothing else is stored. Two names are the same tester when they match ignoring accents, case and
extra spaces ("Minh Anh" = "minh  ánh"). The real API keeps the names in a JSON-lines file so they survive a
restart; the mock server keeps them in memory.

Pilot (A/B, decided 08/12): each tester is given one arm, "balanced" (7 + 3) or "explore" (2 + 8), and sees only that
mode for the whole pilot (mode = "pilot" in /api/recommend). Arms are drawn in blocks of two (block randomisation):
of every two testers who register one after the other, one gets each arm, in random order, so the arms stay close
to half and half. The arm is kept on the server only: register and login do not return it.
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
ARMS = ("balanced", "explore")


def key(name):
    return " ".join(fold(name).split())


def _name(body):
    name = body.get("name") if isinstance(body, dict) else None
    return " ".join(name.split()) if isinstance(name, str) else ""


class Testers:
    def __init__(self, path=None, rng=None):
        self.path, self.names, self.arms = path, {}, {}     # folded name -> name as registered / arm
        self.rng, self.block = rng or random.SystemRandom(), []
        if path is not None and path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    k = key(row["tester"])
                    self.names[k] = row["tester"]
                    # rows written before arms existed get a fixed arm from the name
                    self.arms[k] = row.get("arm") or ARMS[zlib.crc32(k.encode("utf-8")) % len(ARMS)]

    def __len__(self):
        return len(self.names)

    def next_auto(self):
        used = [int(m.group(1)) for n in self.names if (m := AUTO.fullmatch(n))]
        return f"tester_{max(used, default=0) + 1:02d}"

    def _draw_arm(self):
        if not self.block:
            self.block = list(ARMS)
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
