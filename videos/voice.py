"""Produce one cached Mandarin narration segment per line using a local MeloTTS model."""
from functools import lru_cache
from pathlib import Path
import hashlib
import os
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".local" / "narration"
MODEL = Path(os.environ.get("MELO_MODEL", ROOT / ".local" / "vits-melo-tts-zh_en"))
sys.path.insert(0, str(ROOT / ".local" / "voice-deps"))
RATE = 44100
SPEED = 0.90


@lru_cache(None)
def synthesizer():
    import sherpa_onnx as tts
    m = tts.OfflineTtsVitsModelConfig(
        model=str(MODEL / "model.onnx"), lexicon=str(MODEL / "lexicon.txt"),
        tokens=str(MODEL / "tokens.txt"), dict_dir=str(MODEL / "dict"),
        noise_scale=.48, noise_scale_w=.48)
    return tts.OfflineTts(tts.OfflineTtsConfig(model=tts.OfflineTtsModelConfig(vits=m, num_threads=3)))


def phrase(text):
    import numpy as np
    # Use full Chinese readings for numbers and for a few ambiguous words.
    spoken = text.replace("重的那一份", "重复的那一份").replace("重新", "从新")
    key = hashlib.sha256(f"melo-1-{SPEED}-{spoken}".encode()).hexdigest()[:20]
    CACHE.mkdir(exist_ok=True, parents=True)
    path = CACHE / (key + ".wav")
    if not path.exists():
        audio = synthesizer().generate(spoken, speed=SPEED)
        assert audio.sample_rate == RATE
        data = np.array(audio.samples, dtype=np.float32)
        live = np.nonzero(abs(data) > .012)[0]
        if not live.size:
            raise ValueError(text)
        data = data[max(0,live[0]-3000):live[-1]+5000]
        data *= min(.93 / max(abs(data.min()), abs(data.max())), .127 / np.sqrt((data**2).mean()))
        data[:400] *= np.linspace(0, 1, 400)
        data[-400:] *= np.linspace(1, 0, 400)
        temp = path.with_suffix(f".{os.getpid()}.tmp")
        with wave.open(str(temp), "wb") as out:
            out.setparams((1, 2, RATE, 0, "NONE", "NONE"))
            out.writeframes((data * 32760).astype("<i2").tobytes())
        temp.replace(path)
    with wave.open(str(path), "rb") as f:
        return f.readframes(f.getnframes())


if __name__ == "__main__":
    import importlib
    for name in sys.argv[1:]:
        mod, _, attr = name.partition(".")
        module = importlib.import_module(mod)
        groups = [getattr(module, attr)] if attr else [e[1] for e in module.EPISODES.values()]
        for group in groups:
            sec = sum(len(phrase(row[1]))/RATE/2 for row in group)
            print(f"{name} {len(group)} cues, {sec:.1f}s spoken", flush=True)
