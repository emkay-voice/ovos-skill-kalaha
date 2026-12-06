# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Kalaha: the rules and Emkay's play, without speech or pictures.

Two rows of six holes and a kalaha (store) at each end. The holes are
numbered round the board the way the stones go: yours 1 to 6, left to right
on your side, then your kalaha, then Emkay's holes 7 to 12 along the far
side, then Emkay's kalaha.

    [E]  12 11 10  9  8  7
          1  2  3  4  5  6  [Y]

You take all the stones of one of your holes and sow them one by one into
the next holes, round the board - into your own kalaha, never into the
other's. The last stone in your own kalaha: another turn. The last stone in
an empty hole of your own, with stones in the hole opposite: those and the
last stone go into your kalaha. When one side is empty, the game is over:
the stones left go to the one whose side they are on. Most stones wins.

The game is a plain dict (saved as JSON): pits (14: 0-5 your holes, 6 your
kalaha, 7-12 Emkay's holes, 13 Emkay's kalaha), turn ("you"/"emkay"),
stones (per hole at the start), level, last {who, hole, path, capture,
again}, moves, over (None, "won", "lost", "draw")."""
import random
import time

YOU, EMKAY = "you", "emkay"
STORE = {YOU: 6, EMKAY: 13}
HOLES = {YOU: range(0, 6), EMKAY: range(7, 13)}
LEVELS = {"easy": 1, "normal": 6, "hard": 12}


def other(side):
    return EMKAY if side == YOU else YOU


def new_game(stones=6, level="normal", first=YOU, seed=None):
    rng = random.Random(seed)
    pits = [stones] * 6 + [0] + [stones] * 6 + [0]
    return {"pits": pits, "turn": first, "stones": stones, "level": level, "last": None, "moves": 0,
            "over": None, "seed": rng.randrange(1 << 30)}


def opposite(i):
    return 12 - i


def owner(i):
    return YOU if i <= 6 else EMKAY


def legal(pits, side):
    return [i for i in HOLES[side] if pits[i] > 0]


def sow(pits, side, i):
    """Sow hole i for side. Returns (pits, path, capture, again)."""
    pits = list(pits)
    n, pits[i] = pits[i], 0
    path = []
    j = i
    while n:
        j = (j + 1) % 14
        if j == STORE[other(side)]:
            continue
        pits[j] += 1
        path.append(j)
        n -= 1
    capture = 0
    again = j == STORE[side]
    if not again and owner(j) == side and j != STORE[side] and pits[j] == 1 and pits[opposite(j)] > 0:
        capture = pits[opposite(j)] + 1
        pits[STORE[side]] += capture
        pits[j] = pits[opposite(j)] = 0
    return pits, path, capture, again


def finish(pits):
    """When one side is empty, the stones left go home. Returns (pits, over?)."""
    if any(pits[i] for i in HOLES[YOU]) and any(pits[i] for i in HOLES[EMKAY]):
        return pits, False
    pits = list(pits)
    for side in (YOU, EMKAY):
        for i in HOLES[side]:
            pits[STORE[side]] += pits[i]
            pits[i] = 0
    return pits, True


def result(pits):
    if pits[6] > pits[13]:
        return "won"
    if pits[6] < pits[13]:
        return "lost"
    return "draw"


# -- Emkay's play ---------------------------------------------------------------------

def _value(pits, me):
    them = other(me)
    return (pits[STORE[me]] - pits[STORE[them]]) + 0.25 * (sum(pits[i] for i in HOLES[me]) - sum(pits[i] for i in HOLES[them]))


def _search(pits, side, me, depth, alpha, beta, deadline):
    pits, over = finish(pits)
    if over:
        diff = pits[STORE[me]] - pits[STORE[other(me)]]
        return 1000 * (diff > 0) - 1000 * (diff < 0) + diff
    if depth == 0 or time.time() > deadline:
        return _value(pits, me)
    moves = sorted(legal(pits, side), key=lambda i: -((i + pits[i]) % 14 == STORE[side]))
    best = -10 ** 9 if side == me else 10 ** 9
    for i in moves:
        after, _, _, again = sow(pits, side, i)
        nxt = side if again else other(side)
        v = _search(after, nxt, me, depth - (0 if again else 1), alpha, beta, deadline)
        if side == me:
            best = max(best, v)
            alpha = max(alpha, v)
        else:
            best = min(best, v)
            beta = min(beta, v)
        if alpha >= beta:
            break
    return best


def choose(pits, side, level="normal", seed=0, budget=1.2):
    rng = random.Random(seed)
    moves = legal(pits, side)
    if level == "easy":
        extra = [i for i in moves if (i + pits[i]) % 14 == STORE[side]]
        return extra[0] if extra and rng.random() < 0.5 else rng.choice(moves)
    deadline = time.time() + budget
    best = moves[0]
    for depth in range(1, LEVELS.get(level, 6) + 1):
        scored = []
        for i in moves:
            after, _, _, again = sow(pits, side, i)
            v = _search(after, side if again else other(side), side, depth - (0 if again else 1), -10 ** 9, 10 ** 9, deadline)
            scored.append((v, i))
        if time.time() > deadline and depth > 1:
            break
        top = max(v for v, _ in scored)
        best = rng.choice([i for v, i in scored if v == top])
    return best


# -- the game by voice -------------------------------------------------------------------

class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, capital=True, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        return text[:1].upper() + text[1:] if capital else text

    def _said(self, utterance, key):
        from .spoken_numbers import _normalize
        said = f" {_normalize(utterance)} "
        return any(f" {_normalize(w)} " in said for w in self.words.get(key, []))

    def numbers(self, utterance):
        from .spoken_numbers import numbers_in
        return [n for n in numbers_in(utterance, self.words.get("lang", "en"), top=12) if 1 <= n <= 12]

    def place(self, i, side):
        """A pit as said: "hole 9", "your kalaha", "my kalaha" (side: who is speaking - always Emkay)."""
        if i == 6:
            return self.say("your_store", capital=False)
        if i == 13:
            return self.say("my_store", capital=False)
        return self.say("hole", capital=False, n=self.hole(i))

    @staticmethod
    def hole(i):
        return i + 1 if i < 6 else i

    @staticmethod
    def index(hole):
        return hole - 1 if hole <= 6 else hole

    def score(self):
        p = self.g["pits"]
        return self.say("score", you=p[6], me=p[13])

    def prompt(self):
        return self.say("your_turn")

    def describe(self):
        g = self.g
        if g["moves"] == 0:
            text = self.say("rules", stones=g["stones"])
            if g["turn"] == EMKAY:
                return text + " " + self._emkay()
            return text + " " + self.prompt()
        return self.score() + " " + self.prompt()

    def _move_text(self, who, i, n, path, capture, again):
        last = path[-1]
        if who == YOU:
            text = self.say("you_take", hole=self.hole(i), n=n, last=self.place(last, who))
        else:
            text = self.say("i_take", hole=self.hole(i), n=n, last=self.place(last, who))
        if capture:
            opp = opposite(last)
            key = "you_capture" if who == YOU else "i_capture"
            text += " " + self.say(key, n=capture - 1, hole=self.hole(opp), total=capture)
        if again and not self.g["over"]:
            text += " " + self.say("you_again" if who == YOU else "i_again")
        return text

    def _end(self):
        g = self.g
        g["pits"], over = finish(g["pits"])
        if not over:
            return None
        g["over"] = result(g["pits"])
        return self.say("end_" + g["over"], you=g["pits"][6], me=g["pits"][13])

    def _emkay(self):
        """Emkay plays its turn - more than one move after a last stone in its kalaha."""
        g = self.g
        texts = []
        while g["turn"] == EMKAY and not g["over"]:
            i = choose(g["pits"], EMKAY, g["level"], seed=g["seed"] + g["moves"])
            n = g["pits"][i]
            g["pits"], path, capture, again = sow(g["pits"], EMKAY, i)
            g["last"] = {"who": EMKAY, "hole": i, "path": path, "capture": capture, "again": again}
            g["moves"] += 1
            end = self._end()
            texts.append(self._move_text(EMKAY, i, n, path, capture, again))
            if end:
                texts.append(end)
                return " ".join(texts)
            if not again:
                g["turn"] = YOU
        return " ".join(texts) + " " + self.prompt()

    def handle(self, utterance):
        g = self.g
        if self._said(utterance, "help"):
            return self.say("help")
        if self._said(utterance, "repeat") and g["last"]:
            last = g["last"]
            n = len(last["path"])
            return self._move_text(last["who"], last["hole"], n, last["path"], last["capture"], last["again"])
        numbers = self.numbers(utterance)
        if self._said(utterance, "count_q"):
            if numbers:
                return self.say("count", hole=numbers[-1], n=g["pits"][self.index(numbers[-1])])
            return self.say("say_hole")
        if self._said(utterance, "score_q"):
            return self.score() + " " + self.prompt()
        if not numbers:
            return self.say("say_hole")
        hole = numbers[-1]
        i = self.index(hole)
        if i not in HOLES[YOU]:
            return self.say("not_yours", hole=hole)
        if not g["pits"][i]:
            return self.say("empty", hole=hole)
        n = g["pits"][i]
        g["pits"], path, capture, again = sow(g["pits"], YOU, i)
        g["last"] = {"who": YOU, "hole": i, "path": path, "capture": capture, "again": again}
        g["moves"] += 1
        end = self._end()
        text = self._move_text(YOU, i, n, path, capture, again)
        if end:
            return text + " " + end
        if again:
            return text + " " + self.prompt()
        g["turn"] = EMKAY
        return text + " " + self._emkay()
