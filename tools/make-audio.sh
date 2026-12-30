#!/bin/bash
# Genere les sons du jeu avec la voix coreenne du Mac (a lancer sur macOS).
# Usage : bash tools/make-audio.sh   (depuis la racine du depot)
# Ancienne methode : les sons du jeu viennent maintenant de tools/make-audio-melotts.py.
set -e
VOICE="${VOICE:-Yuna}"
RATE="${RATE:-150}"
if ! say -v '?' | grep -q "^$VOICE "; then
  echo "Voix $VOICE absente. Voix coreennes installees :"; say -v '?' | grep -i ko_KR || true
  echo "Installer : Reglages Systeme > Accessibilite > Contenu enonce > Voix du systeme > Gerer les voix > Coreen > Yuna"; exit 1
fi
mkdir -p audio
TMP=$(mktemp -d)
n=0
while IFS=$'\t' read -r name text; do
  [ -z "$name" ] && continue
  out="audio/$name.m4a"
  [ -s "$out" ] && continue
  say -v "$VOICE" -r "$RATE" -o "$TMP/a.aiff" "$text"
  afconvert -f m4af -d aac -b 48000 -c 1 "$TMP/a.aiff" "$out"
  n=$((n+1)); [ $((n % 200)) -eq 0 ] && echo "$n sons..."
done < tools/textes.txt
rm -rf "$TMP"
echo "Fini : $(ls audio | wc -l) fichiers, $(du -sh audio | cut -f1)"
