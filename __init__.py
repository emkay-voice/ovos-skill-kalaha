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

"""Kalaha against Emkay, by voice.

"Play Kalaha" - your holes are 1 to 6, Emkay's 7 to 12, numbered round the
board the way the stones go. Say the hole you take ("I take 3"); Emkay
tells where the last stone lands, and the screen shows where every stone
went. Then Emkay takes a hole of its own - play on the screen, or on your
own board and sow Emkay's stones as it says. Easy, normal and hard; three to
six stones a hole. The game is saved as you go - also for your other devices
with My Emkay. Made for Emkay, works on any OpenVoiceOS."""
from .boardgame import BoardGameSkill, normalize
from .engine import EMKAY, YOU, Game, new_game
from .picture import compose


class KalahaSkill(BoardGameSkill):
    WORDS = "kalaha.json"
    VOC = "kalaha_skill"
    BUS = "kalaha"
    URI = "kalaha:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-kalaha/main/icon.png"
    BACKGROUND = "#141a12"

    def _choice(self, utterance, key):
        said = f" {normalize(utterance)} "
        for name, spoken in self._words().get(key, {}).items():
            if any(f" {normalize(w)} " in said for w in spoken):
                return name
        return None

    def wants_new(self, utterance):
        if not utterance:
            return False
        return bool(self._choice(utterance, "levels") or self._choice(utterance, "stones")
                    or self.match(utterance, "emkay_first"))

    def new_game(self, utterance=""):
        stones = int(self._choice(utterance, "stones") or 6)
        first = EMKAY if utterance and self.match(utterance, "emkay_first") else YOU
        return new_game(stones, self._choice(utterance, "levels") or "normal", first)

    def make_game(self, g):
        return Game(g, self._words())

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        return {"score": f'{g["pits"][6]} – {g["pits"][13]}', "level": g["level"]}
