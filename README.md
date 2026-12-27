# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-kalaha/main/icon.png' card_color='#365314' width='50' height='50' style='vertical-align:bottom'/> Kalaha

**Kalaha against Emkay, by voice.** The holes are numbered round the board the way the stones go:
yours 1 to 6, Emkay's 7 to 12. Say the hole you take – *"I take 3"* – and Emkay tells where the
last stone lands, while the screen shows where every stone went. Then Emkay takes a hole of its
own. Play on the screen – or on your own board, and sow Emkay's stones as it says. Made for
[Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-kalaha/main/screenshot.png' alt='Kalaha on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-kalaha/main/screenshot-portrait.png' alt='Kalaha on a standing screen' height='300'/>

## Examples

```
"play Kalaha"                   "start Kalaha over"
"I take 3"    "hole 5"    "6"
"how many stones in 9?"         "what was your move?"     "score"
"play an easy Kalaha"           "play Kalaha with four stones"    "play Kalaha, you start"
"show the rules"                "help"                    "stop playing"

"spil Kalaha", "jeg tager 3", "hvor mange sten er der i 9", "hvad var dit træk",
"spil Kalaha, du starter", "vis reglerne", "stop spillet"                    (Danish)
```

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too.

```
[Emkay]  12 11 10  9  8  7
          1  2  3  4  5  6  [You]
```

- Take all the stones of one of your holes and sow them one by one into the next holes, round the
  board – into your own kalaha, never into Emkay's.
- The last stone in your own kalaha: you take another turn.
- The last stone in an empty hole of yours, with stones in the hole opposite: all those and the
  last stone go into your kalaha.
- When one side is empty, the game is over: the stones left go to the one whose side they are on.
  Most stones wins.

## Following the stones

On the screen, the last move is shown as it went: the hole it was taken from is ringed with a dashed
line, every hole a stone went into gets a small number – 1, 2, 3 … in the order of sowing – and the
last one is ringed in gold. Every hole shows how many stones are in it. So on a real board you can
sow Emkay's stones one by one and check where they go, and see your own move again.

## Emkay's play

Emkay looks ahead with a minimax search (alpha-beta) – one move on *easy* (and it likes an extra
turn), six on *normal*, twelve on *hard* – within about a second. Extra turns are part of the
search, so it hunts them, and captures, and keeps its stones away from yours.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Kalaha is a common play skill
too: when OCP searches for "Kalaha", the skill answers with the game (`MediaType.GAME`), and OCP hands
it over. When the game ends, OCP is told, so *pause*, *next* and *play* are the music's again.

## Saved as you go

After every move the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play Kalaha* goes on where you were. *Start Kalaha over* starts again.

## Pictures

A long wooden board with its twelve holes and two kalahas, the stones as glossy marbles, every hole
numbered with its count. One plain SVG, so it shows on every screen, the Mark II's too. On a
standing screen – Emkay on a phone – the board stands too. No background music.

## Settings

In the control panel (*Kalaha*, under Everyday): the game on now or the saved one, start it on the
device, start over, stop – and **Show pictures** and **Layout**.

Your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-kalaha.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `pictures` | `true` | Show pictures on the screen |
| `layout` | `"auto"` | `"auto"` (as the screen stands), `"portrait"` or `"landscape"` |
| `answer_seconds` | `60` | How long it waits for your move before it says "take your time" |
| `break_seconds` | `600` | After "I need a break": how long it listens for "ready" before it wants the wake word |
| `calm` | not set | `true` gives half as long again to answer. Not set, it follows the learner in [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core), if you have it |

For example, more time to think:

```json
{
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your line inside its `{ }` and keep
the rest. Changes work from the next game.

## For developers

The rules and Emkay's play (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("I take 3")`. The game is a small dict that is saved as JSON. The
words of each language are in `locale/<lang>/kalaha.json`; spoken numbers are in
`spoken_numbers.py`. `boardgame.py` is what every board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #boardgame #kalaha #mancala #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-kalaha/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
