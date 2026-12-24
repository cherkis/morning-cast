"""Reads a script aloud with the free Kokoro voice and adds a little guitar."""
import subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
hz = lambda m: 440 * 2 ** ((m - 72) / 12)  # three semitones down, for warmth


def pluck(f, d, gain):
    n, N = int(SR * d), int(SR / f)
    b = np.random.default_rng(int(f)).uniform(-1, 1, N)
    buf = np.convolve(np.r_[b, b, b], np.ones(6) / 6, "same")[N:2 * N]
    o = np.zeros(n)
    for i in range(0, n, N):
        m = min(N, n - i); o[i:i + m] = buf[:m]
        buf = .996 * (.5 * buf + .5 * np.roll(buf, 1))
    return gain * o * np.minimum(1, np.linspace(d * 8, 0, n))


def tune(melody, chords, beat=.5):
    o = np.zeros(int(SR * beat * (len(chords) * 3 + 5)))
    def put(t, x):
        i = int(t * SR); x = x[:len(o) - i]; o[i:i + len(x)] += x
    t = 0
    for m, d in melody: put(t * beat, pluck(hz(m), d * beat + 1.5, .6)); t += d
    for b, c in enumerate(chords):
        for j, m in enumerate(c): put((b * 3 + j) * beat, pluck(hz(m), 2, .28))
    k = int(SR * 1.2); o[-k:] *= np.linspace(1, 0, k)
    return o / np.abs(o).max() * .32


# Minuet in G, from the notebook of Anna Magdalena Bach (Christian Petzold)
G, C, D = (43, 50, 59), (48, 55, 64), (50, 57, 66)
A1 = [(74, 1), (67, .5), (69, .5), (71, .5), (72, .5), (74, 1), (67, 1), (67, 1)]
A2 = [(76, 1), (72, .5), (74, .5), (76, .5), (78, .5), (79, 1), (67, 1), (67, 1)]
A3 = [(72, 1), (74, .5), (72, .5), (71, .5), (69, .5), (71, 1), (72, .5), (71, .5), (69, .5), (67, .5)]
MUSIC = {"intro": (A1 + A2, [G, G, C, G]), "mid": (A2 + A3, [C, G, C, G]), "short": (A1, [G, G]),
         "outro": (A3 + [(69, 1), (71, .5), (69, .5), (67, .5), (66, .5), (67, 3)], [C, G, D, G])}


def record(seq, path, title, cfg):
    """seq holds ("say"|"verse", voice, text), ("pause", seconds) or ("music", name). Returns the length in seconds."""
    so = ort.SessionOptions(); so.intra_op_num_threads = 1
    k = Kokoro.from_session(ort.InferenceSession("models/kokoro-v1.0.onnx", so, providers=["CPUExecutionProvider"]),
                            "models/voices-v1.0.bin")
    quiet = lambda s: np.zeros(int(SR * s))
    def speak(step):
        kind = step[0]
        if kind == "pause": return quiet(step[1])
        if kind == "music": return np.r_[quiet(.5), tune(*MUSIC[step[1]]), quiet(.3)]
        text = step[2]
        for a, b in cfg["say"].items(): text = text.replace(a, b)
        if kind == "verse": text = text.replace('"', "")
        a, _ = k.create(text, voice=step[1], speed=.86 if kind == "verse" else .97,
                        lang="en-gb" if step[1][0] == "b" else "en-us")
        return np.r_[a / max(np.abs(a).max(), .01) * .8, quiet(.12 if kind == "verse" else .45)]
    with ThreadPoolExecutor(4) as ex: audio = np.concatenate(list(ex.map(speak, seq)))
    with tempfile.NamedTemporaryFile(suffix=".wav") as w:
        sf.write(w.name, audio, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w.name, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "44100", "-ac", "1", "-b:a", "96k", "-metadata", f"title={title}", str(path)], check=True)
    return round(len(audio) / SR)
