"""Reads a script aloud with the free Kokoro voice and adds a little shakuhachi."""
import subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
NOTE = Path(__file__).with_name("assets") / "shakuhachi.ogg"  # one long A on a shakuhachi, 440 Hz

# Short phrases: (semitones from A, seconds, how it starts: semitones off the note, loudness)
MUSIC = {"intro": [(3, .16, 0, .7), (0, 2.3, 0, 1), (-2, .9, 1, .8), (-7, 2.4, .6, .9)],
         "mid": [(-7, 1.5, -1, .8), (-2, .5, 0, .8), (0, 2.6, -.8, 1)],
         "short": [(-7, 2.8, -1, .9)]}


def flute(phrase):
    """Plays a phrase by bending the recorded note, with a breath at the start of each tone, slow vibrato and a little room."""
    note, sr = sf.read(NOTE, dtype="float64")
    note = note[int(.3 * sr):int(8.2 * sr)] if note.ndim == 1 else note[int(.3 * sr):int(8.2 * sr), 0]
    rng, pitch, loud, breath = np.random.default_rng(7), [], [], []
    for semi, d, off, gain in phrase:
        t = np.arange(int(SR * d)) / SR
        swell = np.clip((t - .7) / 1.2, 0, 1)
        wave = np.sin(2 * np.pi * np.cumsum(3.6 + 1.2 * swell) / SR)
        pitch.append(semi + off * np.exp(-t / .09) + .28 * swell * wave)
        fade = np.clip((d - t) / (min(d, 2.8) * .55), 0, 1) ** 1.5
        loud.append(gain * (1 - np.exp(-t / .05)) * fade * (1 + .22 * swell * wave))
        breath.append(gain * (.10 * np.exp(-t / .12) + .018 * fade) * np.minimum(1, t / .015))
    pitch, loud, breath = map(np.concatenate, (pitch, loud, breath))
    where = np.cumsum(2 ** (pitch / 12)) * sr / SR
    tone = np.interp(where % (len(note) - 1), np.arange(len(note)), note) / np.abs(note).max()
    air = np.convolve(rng.normal(0, 1, len(tone)), np.hanning(9) * np.cos(np.arange(9) * .9), "same")
    dry = np.r_[tone * loud + air * breath, np.zeros(int(SR * 1.2))]
    n = int(SR * 1.6)
    room = np.convolve(rng.normal(0, 1, n), np.ones(5) / 5, "same") * np.exp(-np.arange(n) / SR / .35)
    size = 2 ** int(np.ceil(np.log2(len(dry) + n)))
    wet = np.fft.irfft(np.fft.rfft(dry, size) * np.fft.rfft(room / np.sqrt((room ** 2).sum()), size), size)[:len(dry)]
    o = dry + .3 * wet
    k = int(SR * .6); o[-k:] *= np.linspace(1, 0, k)
    return o / np.abs(o).max() * .3


def record(seq, path, title, cfg):
    """seq holds ("say"|"verse", voice, text), ("pause", seconds) or ("music", name). Returns the length in seconds."""
    so = ort.SessionOptions(); so.intra_op_num_threads = 1
    k = Kokoro.from_session(ort.InferenceSession("models/kokoro-v1.0.onnx", so, providers=["CPUExecutionProvider"]),
                            "models/voices-v1.0.bin")
    quiet = lambda s: np.zeros(int(SR * s))
    def speak(step):
        kind = step[0]
        if kind == "pause": return quiet(step[1])
        if kind == "music": return np.r_[quiet(.4), flute(MUSIC[step[1]]), quiet(.1)]
        text = step[2]
        for a, b in cfg["say"].items(): text = text.replace(a, b)
        if kind == "verse": text = " ".join(text.replace('"', "").split())  # a stanza is read in one go, led by its punctuation
        a, _ = k.create(text, voice=step[1], speed=.9 if kind == "verse" else .97,
                        lang="en-gb" if step[1][0] == "b" else "en-us")
        return np.r_[a / max(np.abs(a).max(), .01) * .8, quiet(.1 if kind == "verse" else .45)]
    with ThreadPoolExecutor(4) as ex: audio = np.concatenate(list(ex.map(speak, seq)))
    with tempfile.NamedTemporaryFile(suffix=".wav") as w:
        sf.write(w.name, audio, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w.name, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "44100", "-ac", "1", "-b:a", "96k", "-metadata", f"title={title}", str(path)], check=True)
    return round(len(audio) / SR)
