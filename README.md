# HanGuGame

Petit jeu pour apprendre à lire le hangeul (alphabet coréen) : deux modes de jeu.

- Lecture : une syllabe ou un mot s'affiche, il faut choisir la bonne romanisation parmi trois.
- Écoute : on écoute un son, il faut choisir la bonne carte en coréen parmi trois.

Sessions chronométrées de 10 cartes, +5 secondes par erreur, 3 niveaux à débloquer dans chaque mode.

Jouer : https://fred-aka-zef.github.io/HanGuGame/

## Installer sur iPhone

1. Ouvrir l'adresse ci-dessus dans Safari.
2. Partager > « Sur l'écran d'accueil ».

Les temps sont gardés sur le téléphone. Réglages > Exporter permet d'en faire une sauvegarde.

## Mise à jour

Après chaque modification de `index.html`, changer `VERSION` dans `sw.js` pour que les téléphones récupèrent la nouvelle version.

## Sons

Les sons de `audio/` sont générés sur Mac avec [MeloTTS](https://huggingface.co/myshell-ai/MeloTTS-Korean) (licence MIT) par `tools/make-audio-melotts.py`. Après une nouvelle génération, changer aussi `SNDV` dans `index.html`.
