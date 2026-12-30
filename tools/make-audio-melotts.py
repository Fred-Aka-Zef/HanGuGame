"""Genere les sons du jeu avec MeloTTS (voix coreenne, licence MIT). A lancer sur macOS (afconvert).

Usage : python make-audio-melotts.py <dossier melo> <dossier de sortie> [--part i/n] [--seed N] [--only fichier]
<dossier melo> contient src/ (github.com/myshell-ai/MeloTTS, commit 2091453), hf/ (cache Hugging Face
avec myshell-ai/MeloTTS-Korean) et bert-ko/ (kykim/bert-kor-base, poids en safetensors).
--part partage le travail entre plusieurs processus ; --only ne traite que les noms listes dans un fichier.
Les sons deja presents dans le dossier de sortie sont gardes, sauf avec --only.
"""
import argparse, os, pathlib, subprocess, sys, tempfile, types

p = argparse.ArgumentParser()
p.add_argument("melo", type=pathlib.Path); p.add_argument("sortie", type=pathlib.Path)
p.add_argument("--part", default="0/1"); p.add_argument("--seed", type=int, default=0)
p.add_argument("--only", type=pathlib.Path)
a = p.parse_args()
melo = a.melo.resolve(); part, parts = map(int, a.part.split("/"))
os.environ.update(HF_HOME=str(melo / "hf"), HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
sys.path.insert(0, str(melo / "src"))
# Les autres langues de MeloTTS tirent des dependances inutiles ici : modules vides a la place.
for m in ("chinese", "japanese", "english", "chinese_mix", "french", "spanish", "chinese_bert", "english_bert", "spanish_bert", "french_bert"):
    x = sys.modules[f"melo.text.{m}"] = types.ModuleType(f"melo.text.{m}"); x.get_bert_feature = None

import numpy as np, soundfile as sf, torch
if not hasattr(torch.jit, "script"): torch.jit.script = lambda f: f  # retire des torch recents
torch.set_num_threads(2)
from melo.api import TTS
from melo.text import korean
korean.model_id = str(melo / "bert-ko")

g2p_origine = korean.g2p
def g2p(texte):
    # Le dictionnaire du modele ignore 345 syllabes rares ([UNK]) et les rendrait muettes :
    # pour une syllabe seule, les phonemes sont donc calcules directement.
    if len(texte) != 1: return g2p_origine(texte)
    ph = korean.korean_text_to_phonemes(texte)
    return ["_", *ph, "_"], [0] * (len(ph) + 2), [1, len(ph), 1]
korean.g2p = g2p

# Le modele de contexte (BERT) recoit alors une syllabe connue de meme finale et de voyelle proche :
# avec [UNK], ces syllabes trainaient environ 0,2 s de trop. Les phonemes, eux, restent exacts.
connue = lambda c: korean.tokenizer.tokenize(c) != ["[UNK]"]
def voisine(c):
    n = ord(c) - 0xAC00; i, v, f = n // 588, n % 588 // 28, n % 28
    for vv in (v, {2: 0, 3: 1, 6: 4, 7: 5, 9: 0, 10: 11, 12: 8, 13: 8, 14: 13, 15: 11, 16: 20, 17: 13, 19: 20}.get(v, v), 0):
        for ii in (i, {1: 0, 4: 3, 8: 7, 10: 9, 13: 12}.get(i, i), 0, 3, 9, 11, *range(19)):
            x = chr(0xAC00 + (ii * 21 + vv) * 28 + f)
            if connue(x): return x
    return c
bert_origine = korean.get_bert_feature
korean.get_bert_feature = lambda t, w, d: bert_origine(voisine(t) if len(t) == 1 and not connue(t) else t, w, d)

VOLUME = 0.13  # niveau moyen vise, celui des 12 sons d essai valides
def nettoie(s, sr):
    """Rogne les silences, regle le volume et adoucit les bords."""
    n = sr // 100
    e = np.array([np.sqrt((s[i:i + n] ** 2).mean()) for i in range(0, len(s) - n, n)])
    v = np.where(e > e.max() * 0.02)[0]
    s = s[max(0, v[0] * n - int(.03 * sr)):(v[-1] + 1) * n + int(.08 * sr)]
    s = s * min(VOLUME / np.sqrt((s ** 2).mean()), .95 / abs(s).max())
    f = int(.01 * sr); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    return s

textes = [l.rstrip("\n").split("\t") for l in open(pathlib.Path(__file__).with_name("textes.txt"), encoding="utf-8") if l.strip()]
if a.only:
    noms = set(a.only.read_text().split()); textes = [t for t in textes if t[0] in noms]
a.sortie.mkdir(parents=True, exist_ok=True)
tts = TTS(language="KR", device="cpu"); sr = tts.hps.data.sampling_rate
with tempfile.TemporaryDirectory() as tmp:
    for k, (nom, texte) in enumerate(textes[part::parts]):
        out = a.sortie / f"{nom}.m4a"
        if out.exists() and not a.only: continue
        torch.manual_seed(a.seed)
        s = nettoie(tts.tts_to_file(texte, tts.hps.data.spk2id["KR"], quiet=True), sr)
        wav, m4a = f"{tmp}/a.wav", f"{tmp}/a.m4a"
        sf.write(wav, s, sr)
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", "-c", "1", wav, m4a], check=True)
        pathlib.Path(m4a).replace(out)
        if (k + 1) % 200 == 0: print(k + 1, "sons...", flush=True)
print("Fini", flush=True)
