"""Reads a script aloud with the free Kokoro voice and adds a little shakuhachi."""
import re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
MUSIC = Path(__file__).with_name("assets")  # intro, mid and short: three phrases of solo shakuhachi, played by Todd Barton


def music(name):
    a, _ = sf.read(MUSIC / f"{name}.flac")
    return a / np.abs(a).max() * .4


VOWELS = "aeiouyæɑɐɒɔəɚɛɜɪʊʌøœɨᵻ"
HOLD = "Mozambique"  # stands in for a name while the rest of the sentence is turned into sounds


def sounds(ipa):
    """Standard IPA in the form the voice was trained on: English sounds only, the stress mark right before the vowel."""
    ipa = re.sub(r"[/\[\]().\u0361‿\u0303]", "", ipa.strip())
    for a, b in (("ɝ", "ɜː"), ("r", "ɹ"), ("ʁ", "ɹ"), ("ʀ", "ɹ"), ("g", "ɡ"), ("'", "ˈ"), (":", "ː"), ("x", "k"), ("χ", "k"), ("ç", "ʃ"),
                 ("ø", "ɜː"), ("œ", "ɜː"), ("ɲ", "nj"), ("ʎ", "lj"), ("ɾ", "ɹ"), ("ɫ", "l"), ("ʏ", "ʊ"), ("ɥ", "w"), ("ɣ", "ɡ"), ("β", "b"), ("ːː", "ː")):
        ipa = ipa.replace(a, b)
    ipa = re.sub(r"ɜːɹ(?=[^aeiouæɑɔəɛɪʊʌ]|$)", "ɜː", ipa)
    ipa = re.sub(rf"([ˈˌ])([^{VOWELS}ˈˌ ]+)(?=[{VOWELS}])", r"\2\1", ipa)
    full = re.compile(rf"[{VOWELS.replace('ə', '')}]")  # a short word such as Bach needs its stress too, but not "de" or "von"
    return " ".join(w if "ˈ" in w or not full.search(w) else full.sub(lambda m: "ˈ" + m[0], w, count=1) for w in ipa.split())


def with_names(text, names, phonemize):
    """The sounds of a text in which names are said as listed, or None if it holds none of them."""
    if not names: return None
    known = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    find = re.compile(rf"(?<!\w)({known})([’']s|s)?(?!\w)")
    said = []
    for m in find.finditer(text):
        s = sounds(names[m[1]])
        if m[2]: s += "ᵻz" if s[-1] in "szʃʒ" else "s" if s[-1] in "ptkfθ" else "z"
        said.append(s)
    if not said: return None
    hold = phonemize(HOLD)
    parts = phonemize(find.sub(HOLD, text)).split(hold)
    if len(parts) != len(said) + 1:  # the stand-in came out differently somewhere, so go piece by piece
        parts, last = [], 0
        for m in find.finditer(text): parts.append(text[last:m.start()]); last = m.end()
        parts = [" " * p[:1].isspace() + phonemize(p) + " " * p[-1:].isspace() if p.strip() else p for p in parts + [text[last:]]]
    return parts[0] + "".join(s + p for s, p in zip(said, parts[1:]))


def record(seq, path, title, cfg, names={}):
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
        lang = "en-gb" if step[1][0] == "b" else "en-us"
        said = with_names(text, names, lambda t: k.tokenizer.phonemize(t, lang))
        a, _ = k.create(said or text, voice=step[1], speed=.9 if kind == "verse" else .97, lang=lang, is_phonemes=bool(said))
        return np.r_[a / max(np.abs(a).max(), .01) * .8, quiet(.1 if kind == "verse" else .45)]
    with ThreadPoolExecutor(4) as ex: audio = np.concatenate(list(ex.map(speak, seq)))
    with tempfile.NamedTemporaryFile(suffix=".wav") as w:
        sf.write(w.name, audio, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w.name, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "44100", "-ac", "1", "-b:a", "96k", "-metadata", f"title={title}", str(path)], check=True)
    return round(len(audio) / SR)
