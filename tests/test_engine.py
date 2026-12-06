"""Kalaha's rules, Emkay's play and the game by voice in every language."""
import random

import pytest

from conftest import LANGS, words_for
from ovos_skill_kalaha import engine as E
from ovos_skill_kalaha.spoken_numbers import words_for as spoken


def test_sowing_skips_the_others_kalaha():
    pits = [0] * 14
    pits[5] = 9                                  # hole 6, nine stones
    after, path, capture, again = E.sow(pits, E.YOU, 5)
    assert 13 not in path and path[0] == 6 and len(path) == 9
    assert sum(after) == 9


def test_last_stone_in_own_kalaha_gives_another_turn():
    g = E.new_game(6)
    after, path, capture, again = E.sow(g["pits"], E.YOU, 0)   # hole 1, 6 stones -> 2..6 and the kalaha
    assert again and path[-1] == 6


def test_capture():
    pits = [0] * 14
    pits[0], pits[11] = 1, 5                     # hole 1 -> empty hole 2, opposite is hole 11
    after, path, capture, again = E.sow(pits, E.YOU, 0)
    assert capture == 6 and after[6] == 6 and after[1] == after[11] == 0


def test_no_capture_opposite_empty():
    pits = [0] * 14
    pits[0], pits[7] = 1, 3
    after, path, capture, again = E.sow(pits, E.YOU, 0)
    assert capture == 0 and after[1] == 1


def test_end_sweeps_the_rest():
    pits = [0] * 14
    pits[6], pits[13], pits[8] = 10, 20, 5
    after, over = E.finish(pits)
    assert over and after[13] == 25 and E.result(after) == "lost"


def test_stones_are_kept():
    for seed in range(5):
        g = E.new_game(4, seed=seed)
        rng = random.Random(seed)
        side = E.YOU
        while True:
            pits, over = E.finish(g["pits"])
            if over:
                break
            i = rng.choice(E.legal(g["pits"], side))
            g["pits"], _, _, again = E.sow(g["pits"], side, i)
            assert sum(g["pits"]) == 48
            side = side if again else E.other(side)


def test_emkay_takes_the_extra_turn_and_the_capture():
    pits = [0] * 14
    pits[12], pits[8] = 1, 4                     # hole 12, one stone -> its kalaha
    assert E.choose(pits, E.EMKAY, "normal") == 12
    pits = [0] * 14
    pits[7], pits[4], pits[9] = 1, 9, 2          # hole 7 -> empty hole 8, opposite is your hole 5 (9 stones)
    assert E.choose(pits, E.EMKAY, "normal") == 7


@pytest.mark.parametrize("level", ["normal", "hard"])
def test_emkay_beats_a_random_player(level, words):
    for seed in range(3):
        g = E.new_game(level=level, seed=seed)
        game = E.Game(g, words)
        rng = random.Random(seed)
        while not g["over"]:
            game.handle(str(E.Game.hole(rng.choice(E.legal(g["pits"], E.YOU)))))
        assert g["over"] == "lost", (level, seed)


def test_wrong_holes_are_explained(words):
    g = E.new_game()
    game = E.Game(g, words)
    assert "7" in game.handle("I take 7")
    assert "1 to 6" in game.handle("hello")
    game.handle("1")                             # 6 stones: last in your kalaha, again
    assert g["turn"] == E.YOU
    assert "empty" in game.handle("1")


def test_emkay_first(words):
    g = E.new_game(first=E.EMKAY)
    game = E.Game(g, words)
    text = game.describe()
    assert g["turn"] == E.YOU and g["moves"] >= 1 and "hole" in text


@pytest.mark.parametrize("lang", LANGS)
def test_by_voice_in_every_language(lang):
    w = words_for(lang)
    num = spoken(w["lang"])
    g = E.new_game(seed=2)
    game = E.Game(g, w)
    assert game.describe()
    game.handle(num[3][0])
    assert g["pits"][2] == 0 and g["moves"] >= 2, lang
    for key in ("help", "score_q", "repeat"):
        assert game.handle(w[key][0]), (lang, key)
    assert game.handle(f"{w['count_q'][0]} {num[9][0]}"), lang
