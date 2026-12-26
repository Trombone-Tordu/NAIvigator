# NAIvigator

[English](README.md)

Un navigateur personnel pour agent IA sur un serveur Linux sans écran. L'agent le
pilote entièrement, vous le regardez et l'écoutez en direct, et les vidéos qu'il
ouvre deviennent des notes reliées (images + paroles).

| Besoin | Brique utilisée |
|---|---|
| Navigateur | Chromium de Playwright, sur un écran virtuel Xvfb |
| Pilotage par l'IA | [Playwright MCP](https://github.com/microsoft/playwright-mcp) |
| Son | PulseAudio privé (sortie virtuelle) |
| Direct | ffmpeg, MP4 fragmenté dans une page web |
| Analyse vidéo | ffmpeg (images) + whisper.cpp sur CPU (paroles) |
| Notes | [SilverBullet](https://silverbullet.md), Markdown et `[[liens]]` |

## Installation

Prérequis : `Xvfb`, `ffmpeg`, `node`/`npm`, `python3`, `curl`, `unzip`, et pour les
paroles [whisper.cpp](https://github.com/ggml-org/whisper.cpp) avec un modèle.
Testé sur Ubuntu 26.04.

```sh
sudo sh install-sudo.sh   # PulseAudio + profil AppArmor du bac à sable
sh install.sh             # sans sudo
naivigator start              # naivigator stop / status
```

Chemins de whisper.cpp : variables `NAIVIGATOR_WHISPER` et `NAIVIGATOR_MODEL`
(dans le service : `systemctl --user edit naivigator`).

La langue (page, notes, messages, navigateur) suit celle du système ; anglais par défaut.
Pour la forcer : `NAIVIGATOR_LANG=en_US`.

## Regarder et écouter

Tout écoute sur `127.0.0.1`. Depuis votre poste :

```sh
ssh -N -L 8765:127.0.0.1:8765 -L 3030:127.0.0.1:3030 UTILISATEUR@SERVEUR
```

- direct : <http://127.0.0.1:8765> (fenêtre sans barres, adresse affichée au-dessus ; bouton « Son on/off »,
  quelques secondes de retard ;
  le volet du bas liste les commandes de l'agent, texte saisi compris ;
  le volet de droite transcrit le son en direct, avec une douzaine de secondes de retard,
  et analyse le son, musique comprise : niveau, rythme estimé, spectrogramme)
- notes : <http://127.0.0.1:3030> (lecture seule)

« Prendre la main » : cliquer, défiler, taper et coller dans le direct (image en
retard de quelques secondes). L'agent est refusé pendant ce temps et la frappe n'est pas
journalisée. Ensuite, il agit avec les sessions que vous avez ouvertes : déconnectez-vous
si vous ne le voulez pas.

## Brancher un agent

`install.sh` génère `mcp.json`. Sur le serveur :

```sh
claude --mcp-config ~/naivigator/mcp.json
```

Depuis un autre poste, la commande MCP est `ssh UTILISATEUR@SERVEUR <command> <args>`
avec les valeurs de `mcp.json`. Consignes pour l'agent : [AGENT.md](AGENT.md).

## Vérifier

`python3 test.py` (service démarré) : ouvre une vidéo avec de la parole via MCP,
l'enregistre et vérifie la transcription et le son.

`naivigator video NOM -t 30 -a` ajoute à la note le rythme estimé et un spectrogramme
(absents par défaut).

## Limites et sécurité

- L'enregistrement se fait en temps réel, et filme tout l'écran du navigateur.
- whisper ne transcrit que la parole : pour la musique et les bruits, l'agent
  dispose du niveau, du rythme estimé et du spectrogramme, pas d'une véritable écoute.
- Contenus protégés (DRM : Netflix, etc.) : non pris en charge.
- Tout utilisateur local du serveur peut piloter le navigateur (port 9222).
- L'agent navigue depuis le serveur : il peut atteindre ses services locaux, et une
  page malveillante peut tenter de le manipuler. Surveillez-le.
- Le profil AppArmor autorise les espaces de noms utilisateur au Chromium de
  Playwright (chemin dans `/home`), pour garder son bac à sable actif.
