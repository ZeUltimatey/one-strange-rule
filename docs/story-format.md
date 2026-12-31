# The story format

A story is a text file: a few settings, an empty line, then one line for every sentence. Lines that start with `#` are ignored. Any language and emoji are fine, but invisible control characters are refused. `one-strange-rule check your-file.txt` tells you what is wrong and what you can write instead.

```text
title: In this town, nobody whistles
topic: creepy
hero: girl
sign: PLEASE DO NOT WHISTLE
wears: nothing
does: sneak
cast: the baker = shopkeeper

In this town, nobody is allowed to whistle. | street day | everybody sneak scared | | | follow the rule | | wide
The baker did it once, and the street lights went out. | street night | the baker freeze shocked | | | run away | lights go out
I always thought it was a joke. | bedroom night | me stand sly
So I opened my window and whistled. | bedroom night | me look_around happy
Something whistled back. | bedroom night | me freeze scared | | | nobody | | close
```

## Settings

| Setting | Meaning |
|---|---|
| `title` | name of the video |
| `topic` | `funny`, `creepy`, `school`, `money`, `powers`, `secrets`, `animals`, `feelings` |
| `hero` | who tells the story: `boy` or `girl` |
| `sign` | text on the big sign in town, keep it short |
| `wears` | optional, what everybody wears or carries: `nothing`, `mask`, `party hat`, `crown`, `sunglasses`, `headphones`, `paper bag`, `blindfold`, `umbrella`, `balloon`, `lantern`, `phone`, `book`, `backpack`, `flower`, `bell`, `clock`, `sign`, `pillow`, `candle`, or anything from "things in a hand" |
| `does` | optional, how everybody follows the rule, one of the movements below |
| `cast` | optional, other people, like `the baker = shopkeeper, my aunt = woman`. Kinds: `boy`, `girl`, `man`, `woman`, `old man`, `old woman`, `officer`, `teacher`, `mayor`, `doctor`, `shopkeeper`, `stranger`, or `twin` for a copy of the hero. A `*` after the kind means this person does not wear what everybody wears. |
| `description` | optional, text for below the video |

## Story lines

Eight columns with `|` between them. Only the first three are needed.

`sentence | place and time | who, movement, mood | second person | thing | crowd | event | framing`

- **Who** is `me`, `everybody`, `a townsperson`, or a name from `cast`. The second person is written the same way, but cannot be `everybody`.
- **Places:** `street`, `square`, `park`, `forest`, `classroom`, `home`, `bedroom`, `shop`, `town hall`, `basement`
- **Times:** `morning`, `day`, `sunset`, `night`
- **Movements:** `stand`, `walk`, `run`, `sneak`, `talk`, `whisper`, `point`, `wave`, `cheer`, `dance`, `jump`, `hold`, `look_around`, `freeze`, `stare`, `shiver`, `hide`, `sit`, `sleep`, `fall`, `panic`, `cry`, `laugh`, `think`, `bow`, `knock`, `float`
- **Moods:** `calm`, `happy`, `sad`, `scared`, `angry`, `shocked`, `sly`, `proud`, `asleep`
- **Things in a hand:** `phone`, `sign`, `clock`, `lantern`, `book`, `money`, `coin`, `cake`, `balloon`, `umbrella`, `bag`, `ball`, `key`, `letter`, `mask`, `candle`, `flashlight`, `crown`, `trophy`, `flower`, `bread`, `pizza`, `apple`, `ice cream`, `camera`, `bell`, `mirror`, `gift`, `pillow`, `photo`, `broom`, `microphone`, `fish`, `potion`, `egg`
- **Things on the ground:** `door`, `bed`, `table`, `chair`, `television`, `car`, `bus`, `bicycle`, `dog`, `cat`, `bird`, `statue`, `box`, `cage`, `ladder`, `grave`, `well`, `clock tower`, `throne`, `telescope`, `robot`, `fire`, `hole`, `safe`, `piano`, `cake tower`
- **Crowd:** `nobody`, `walk by`, `follow the rule`, `stare`, `run away`, `cheer`, `laugh`, `sleep`, `point`, `panic`, `bow`, `cry`
- **Events:** `none`, `rain`, `snow`, `fog`, `confetti`, `lights go out`, `everyone vanishes`, `everyone floats`, `ground shakes`, `it falls from the sky`, `hero grows huge`, `hero shrinks`
- **Framing:** `wide`, `full`, `medium`, `close`

A thing appears at the moment when the sentence names it, so use its name in the sentence.
