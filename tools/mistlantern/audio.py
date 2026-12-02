"""Compose and synthesize original, deterministic Mistlantern audio."""

import argparse
from dataclasses import dataclass
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import wave

import numpy as np


RATE = 24000
GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"
TAU = math.tau
SCALES = {
    "major": (0, 2, 4, 5, 7, 9, 11),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "minor": (0, 2, 3, 5, 7, 8, 10),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
}


@dataclass(frozen=True)
class Score:
    name: str
    tempo: int
    tonic: int
    scale: str
    lead: str
    energy: float
    motif: tuple
    chords: tuple


SCORES = {
    "title": Score("Lantern at the Ford", 96, 62, "dorian", "flute", .25, (0, 2, 4, 6, 4, 2), (0, 3, 5, 4)),
    "prontera": Score("Bellmarket Morning", 94, 67, "major", "lute", .17, (2, 4, 5, 4, 2, 1), (0, 5, 3, 4)),
    "field": Score("Gold Between the Reeds", 88, 65, "major", "flute", .15, (0, 4, 3, 2, 5, 4), (0, 3, 5, 4)),
    "payon": Score("Junipers at Dusk", 78, 62, "lydian", "bells", .09, (4, 3, 1, 5, 3, 0), (0, 1, 5, 4)),
    "louyang": Score("Lanterns Over the Orchard", 85, 69, "major", "lute", .23, (0, 2, 5, 3, 6, 4), (0, 4, 5, 3)),
    "geffen": Score("Silverglass Road", 99, 60, "dorian", "bells", .35, (0, 1, 4, 3, 5, 2), (0, 2, 3, 6)),
    "byalan": Score("Beneath the Causeway", 84, 64, "lydian", "bells", .23, (2, 3, 6, 4, 5, 2), (0, 6, 1, 3)),
    "sunken": Score("Salt in the Hold", 103, 60, "minor", "lute", .46, (0, 4, 1, 0, -2, 2), (0, 5, 2, 4)),
    "payon_cave": Score("An Echo Cuts the Slate", 74, 61, "phrygian", "bells", .20, (0, 1, 3, 0, -1, 4), (0, 1, 6, 4)),
    "sewer": Score("Under the Sluice", 98, 62, "phrygian", "lute", .50, (0, -1, 2, 1, 4, 3), (0, 6, 1, 4)),
    "glast": Score("The Flintward Hold", 108, 63, "dorian", "strings", .55, (4, 2, 0, 6, 5, 2), (0, 3, 6, 4)),
    "endless": Score("The Stair Without a Sun", 133, 60, "minor", "strings", .86, (0, 0, 4, 5, 3, 6), (0, 5, 3, 6)),
    "boss": Score("Ember Standard", 146, 64, "minor", "brass", 1.0, (0, 4, 7, 5, 6, 3), (0, 5, 2, 4)),
}


def seed(key):
    return int.from_bytes(hashlib.blake2s(key.encode("utf-8"), digest_size=4).digest(), "big")


def time_axis(seconds):
    return np.arange(max(1, round(seconds * RATE)), dtype=np.float32) / RATE


def frequency(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def voice(note, duration, instrument):
    t = time_axis(duration)
    p = TAU * frequency(note) * t
    fade = np.minimum(1, t / .014) * np.minimum(1, (duration - t) / .06)
    if instrument == "flute":
        y = np.sin(p + .16 * np.sin(TAU * 4.8 * t)) + .16 * np.sin(p * 2) + .06 * np.sin(p * 3)
    elif instrument == "bells":
        y = np.exp(-4 * t) * np.sin(p) + .22 * np.sin(p * 2.004) * np.exp(-8 * t) + .14 * np.sin(p * 3.87) * np.exp(-13 * t)
    elif instrument == "lute":
        y = sum(amplitude * np.sin(p * harmonic) * np.exp(-(3 + harmonic) * t)
                for harmonic, amplitude in enumerate((1, .33, .19, .06), 1))
    elif instrument == "brass":
        fade *= np.minimum(1, t / .048)
        y = .66 * np.sin(p + .19 * np.sin(p)) + .24 * np.sin(p * 2) + .15 * np.sin(p * 3)
    else:
        fade *= np.minimum(1, t / .07)
        y = .56 * np.sin(p) + .31 * np.sin(p * 1.003) + .24 * np.sin(p * 2) + .09 * np.sin(p * 3)
    return (y * fade).astype(np.float32)


def mix(audio, at, signal, volume, pan=0):
    start = round(at * RATE) % len(audio)
    length = min(len(signal), len(audio))
    angle = (pan + 1) * math.pi / 4
    stereo = signal[:length, None] * np.array((math.cos(angle), math.sin(angle)), dtype=np.float32) * volume
    split = min(len(audio) - start, length)
    audio[start:start + split] += stereo[:split]
    audio[:length - split] += stereo[split:]


def roll_score(key, score):
    rng = np.random.default_rng(seed("mistlantern-score:" + key))
    beat = 60 / score.tempo
    audio = np.zeros((round(16 * 4 * beat * RATE), 2), dtype=np.float32)
    busy = score.energy > .6

    def note(degree):
        octave, step = divmod(degree, 7)
        return score.tonic + octave * 12 + SCALES[score.scale][step]

    def play(position, pitch, beats, instrument, gain, pan=0):
        y = voice(note(pitch), beats * beat, instrument)
        mix(audio, position * beat, y, gain, pan)
        if instrument in ("flute", "bells", "brass"):
            mix(audio, position * beat + .135, y, gain * .075, -pan * .8)

    for bar in range(16):
        start = bar * 4
        chord = score.chords[bar % 4]
        chord_tones = (chord - 7, chord - 5, chord - 3)
        for index, pitch in enumerate(chord_tones):
            play(start, pitch, 4.05, "strings", (.037 + score.energy * .012), (index - 1) * .52)
        bass_positions = (0, 1.5, 2, 3.5) if busy else (0, 2)
        for index, position in enumerate(bass_positions):
            play(start + position, chord - 14 + (2 if index == 1 else 0), 1.16, "lute", .16 if busy else .10, -.17)
        arpeggio = (0, 2, 4, 7, 4, 2, 7, 4)
        for index, value in enumerate(arpeggio):
            if busy or (index + bar) % 3:
                play(start + index * .5, chord - 7 + value, .54, "lute", .06 if busy else .045, .40)
        accent = (bar // 4) % 4
        rhythm = (0, .5, 1, 1.75, 2.5, 3.25) if busy else (0, 1, 1.75, 2.5, 3.25)
        for index, position in enumerate(rhythm):
            if not busy and accent == 1 and index in (1, 3):
                continue
            degree = score.motif[(index + bar % 4) % len(score.motif)]
            degree += (chord % 3) + (2 if accent == 2 else 0)
            if bar in (7, 15) and index == len(rhythm) - 1:
                degree = 0
            play(start + position, degree, .44 if busy else .88, score.lead, .12 + .03 * score.energy, -.20)
        if score.energy > .31:
            for position in ((0, 1, 2, 3) if busy else (0, 2.5)):
                t = time_axis(.24)
                shape = np.sin(TAU * (52 * t + 4.8 * (1 - np.exp(-20 * t)))) * np.exp(-25 * t)
                mix(audio, (start + position) * beat, shape, .16 * score.energy)
            for position in ((.5, 1.5, 2.5, 3.5) if busy else (3,)):
                t = time_axis(.19)
                noise = rng.normal(0, .45, len(t))
                shape = (noise - np.roll(noise, 1) * .74) * np.exp(-33 * t)
                mix(audio, (start + position) * beat, shape, .12 * score.energy, .27)
    return np.tanh(audio * 2.05)


def effect_kind(name):
    groups = {
        "coins": ("coin", "zeny", "item", "reward", "pickup", "loot", "chest", "craft"),
        "water": ("water", "splash", "swim", "bubble", "aqua", "ice", "frost", "cold", "stormgust"),
        "fire": ("fire", "flame", "burn", "expl", "bomb", "meteor", "eruption", "blast"),
        "magic": ("cast", "spell", "magic", "warp", "teleport", "heal", "bless", "light", "summon", "chant", "skill"),
        "step": ("move", "walk", "step", "sand", "foot", "run"),
        "bow": ("arrow", "bow", "shuriken", "throw", "shoot", "whip", "gust", "wind"),
        "impact": ("attack", "damage", "hit", "strike", "bash", "slam", "kill", "dead", "crash", "clash", "kick"),
        "ui": ("button", "click", "select", "open", "menu", "equip", "cancel", "confirm", "level", "fail", "success"),
    }
    for kind, tokens in groups.items():
        if any(token in name for token in tokens):
            return kind
    return "magic"


def synth_effect(name):
    rng = np.random.default_rng(seed("mistlantern-effect:" + name))
    kind = effect_kind(name)
    durations = {"ui": .14, "step": .19, "bow": .34, "impact": .31,
                 "magic": .67, "coins": .4, "fire": .53, "water": .58}
    duration = durations[kind] * rng.uniform(.86, 1.20)
    t = time_axis(duration)
    rnd = rng.normal(0, .28, len(t))
    base = rng.uniform(.85, 1.18)
    f = {"ui": 540, "step": 87, "bow": 318, "impact": 163,
         "magic": 391, "coins": 780, "fire": 82, "water": 352}[kind] * base
    ramp = np.minimum(t / .006, 1) * np.minimum((duration - t) / .04, 1)
    if kind in ("ui", "magic", "coins"):
        pitch = f * t * (1 + t * (1.05 if kind == "magic" else .2))
        y = np.sin(TAU * pitch) + .37 * np.sin(TAU * pitch * 1.51) + .16 * np.sin(TAU * pitch * 2.03)
        y *= np.exp(-t * (6 if kind == "magic" else 14))
    elif kind == "water":
        y = np.sin(TAU * f * t * (1 - t * .54)) * (.3 + .24 * np.sin(TAU * (9 + base * 6) * t))
        y = (y + rnd * .26) * np.exp(-5 * t)
    elif kind == "bow":
        band = rnd - np.roll(rnd, 1) * .65
        y = (band + .27 * np.sin(TAU * f * t * (1 - t))) * np.exp(-13 * t)
    else:
        growth = {"impact": 15, "step": 25, "fire": 8}[kind]
        thump = .64 * np.sin(TAU * (f * t + 2 * (1 - np.exp(-t * 35))))
        y = (thump + rnd * (.94 if kind == "fire" else .44)) * np.exp(-growth * t)
    return np.tanh(y * ramp * .9)


def pcm_wave(output, audio):
    with wave.open(output, "wb") as writer:
        writer.setparams((2 if audio.ndim == 2 else 1, 2, RATE, 0, "NONE", "not compressed"))
        writer.writeframes(np.rint(np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())


def mp3(path, audio, ffmpeg, title):
    buf = io.BytesIO()
    pcm_wave(buf, audio)
    tmp = path.with_suffix(".tmp.mp3")
    subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-i", "pipe:0",
                    "-codec:a", "libmp3lame", "-b:a", "96k", "-metadata",
                    "title=" + title, "-metadata", "artist=Mistlantern",
                    str(tmp)], input=buf.getvalue(), check=True)
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--game", type=Path, default=GAME)
    args = parser.parse_args()
    root = args.game / "assets"
    manifest = json.loads((root / "manifest.json").read_text())
    assert manifest["bgm"].keys() == SCORES.keys()
    for key, relative in manifest["bgm"].items():
        score = SCORES[key]
        mp3(root / relative, roll_score(key, score), args.ffmpeg, score.name)
        print(f"{key}  {score.tempo} BPM  {score.name}", flush=True)
    for key, relative in manifest["sounds"].items():
        pcm_wave(str(root / relative), synth_effect(key.lower()))
    print(f"Rendered {len(manifest['bgm'])} tracks and {len(manifest['sounds'])} sound effects.", flush=True)


if __name__ == "__main__":
    main()
