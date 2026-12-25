"""Reads a script aloud with the free Kokoro voice and adds a little shakuhachi."""
import subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
MUSIC = Path(__file__).with_name("assets")  # intro, mid and short: three phrases of solo shakuhachi, played by Todd Barton


def music(name):
    a, _ = sf.read(MUSIC / f"{name}.flac")
    return a / np.abs(a).max() * .4


def record(seq, path, title, cfg):
    """seq holds ("say"|"verse", voice, text), ("pause", seconds) or ("music", name). Returns the length in seconds."""
    so = ort.SessionOptions(); so.intra_op_num_threads = 1
    k = Kokoro.from_session(ort.InferenceSession("models/kokoro-v1.0.onnx", so, providers=["CPUExecutionProvider"]),
                            "models/voices-v1.0.bin")
    quiet = lambda s: np.zeros(int(SR * s))
    def speak(step):
        kind = step[0]
        if kind == "pause": return quiet(step[1])
        if kind == "music": return np.r_[quiet(.4), music(step[1]), quiet(.1)]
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
