# Script, voice, captions and sound

## Script formula (measured on the 4 reference scripts, transcribed with ElevenLabs scribe)
- 72-89 words, 3-5 long flowing sentences, ~2.5 words/s including pauses, no pause > 0.3 s.
- Opens on a situation put to the viewer: "If you...", "When a doctor gives you...", "Imagine waking up..."
- Turns on "But", consequences on "So", one concrete number, plain grade-6 words, payoff in the last line, no CTA, no "I".
- Explainers give the answer by ~25 % of the words, then open a second problem ("But...") and close it at the end.

Reference transcripts (style study only, never reuse):
1. *Stitches* (77 w): "When you get stitches, a doctor threads a needle through your wound and pulls it tight to close the skin..."
2. *Armor* (75 w): "If you shot a bullet at ancient armor, some people think it could actually stop the impact. But armor like chain mail..."
3. *Veins* (72 w): "When a doctor gives you a shot, they can sometimes accidentally push the needle all the way through your vein..."
4. *Grave bells* (89 w): "Imagine waking up in a coffin and realizing that you were mistakenly buried alive. Now, this wouldn't happen..."

Our script (109 w, accepted): "If you dropped a penny off a skyscraper, some people think it would hit the ground hard
enough to crack someone's skull. And without air, that fear would make sense, because the falling coin would keep speeding
up until it reached around two hundred miles per hour. But the air pushes back, and since a penny is flat and light, it
stops gaining speed after only about fifty feet, fluttering down at roughly twenty-five miles per hour. So if it landed
on your head, it would just feel like a flick. But a falling pen is a different story, because some can drop point
first, just like an arrow." Facts: Scientific American 2012, physicist Louis Bloomfield (208 mph in vacuum, terminal
velocity ~25 mph after ~50 ft, "like a flick", pens can fall like an arrow). Write numbers as words for the voice.

## Voice (ElevenLabs, `templates/audio/eleven.py`)
- Reference narrator pitch median 162-186 Hz (range ~15 semitones), calm, even, slightly curious.
- Audition the hook line in 4-6 premade voices, measure duration/pitch, let the user choose. Measured: Eric 160 Hz
  (closest pitch), Liam 143 Hz (younger, social-media energy - the user's pick), Brian 98 Hz (too deep), Adam, Chris, Will.
- Model `eleven_multilingual_v2`, stability .45, similarity .75, style .2, speed 0.9-1.0.
- Generate the whole script in one call with timestamps (consistent tone), then `tighten` pauses to ~0.24 s.
- Verify the words with `stt` on the final voice (numbers come back as digits - that is fine).
- Free plan: premade voices only; library voices return 402; no commercial licence. Tell the user.

## Captions (`templates/edit/overlay_spec.py` + `overlay.swift`)
- Group by meaning, 1-3 words, hand-made list of word-index ranges; break after punctuation; numbers as digits
  ("around 200", "about 50 feet", "at roughly 25").
- Card starts 1 frame before its first word, ends 1 frame before the next card. Last card ends ~2 f after the last word.
- Verdana Bold 66 px at 1080 wide, white fill, 9 px near-black stroke, shadow blur 10 / offset 3, centre y = 1500.
- Nothing else on screen (client rule).

## Sound (`eleven.py sfx`, `assemble.py`)
- ElevenLabs sound generation for each visible event: coin release tick, fall whoosh, flutter air, head tap + coin
  bounce, pen whistle, wooden thunk, soft swooshes on dissolves; music: "calm curious documentary, soft piano and light
  pizzicato, 92 bpm, loopable, no drums", 22 s generated, looped with a 1.5 s crossfade, -21 dB under the voice.
- SFX gain by event (-18 dB whooshes … +10-12 dB for tiny ticks/taps that are generated very quietly).
- Final loudnorm I -12, TP -1, LRA 7. You cannot listen - say so and ask the user to check the mix.
