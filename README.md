# NAIvigator

[Français](README.fr.md)

A personal browser for AI agents on a headless Linux server. The agent drives it
completely, you watch and hear it live, and the videos it opens become linked notes
(images + speech).

| Need | Building block |
|---|---|
| Browser | Playwright's Chromium on an Xvfb virtual screen |
| AI control | [Playwright MCP](https://github.com/microsoft/playwright-mcp) |
| Sound | private PulseAudio (virtual output) |
| Live view | ffmpeg, fragmented MP4 in a web page |
| Video analysis | ffmpeg (images) + whisper.cpp on CPU (speech) |
| Notes | [SilverBullet](https://silverbullet.md), Markdown and `[[links]]` |

## Install

Requirements: `Xvfb`, `ffmpeg`, `node`/`npm`, `python3`, `curl`, `unzip`, and for speech
[whisper.cpp](https://github.com/ggml-org/whisper.cpp) with a model. Tested on Ubuntu 26.04.

```sh
sudo sh install-sudo.sh   # PulseAudio + AppArmor profile for the sandbox
sh install.sh             # no sudo
naivigator start          # naivigator stop / status
```

whisper.cpp paths: `NAIVIGATOR_WHISPER` and `NAIVIGATOR_MODEL`
(for the service: `systemctl --user edit naivigator`).

## Language

English by default. The live view, notes, messages and browser follow the system locale;
the interface is translated into French, other locales get English (the browser itself and
websites still use your locale). Override with `NAIVIGATOR_LANG=fr_CA`.

## Watch and listen

Everything listens on `127.0.0.1`. From your computer:

```sh
ssh -N -L 8765:127.0.0.1:8765 -L 3030:127.0.0.1:3030 USER@SERVER
```

- live view: <http://127.0.0.1:8765>: bare browser window with the address shown above it,
  sound toggle, agent command panel (including typed text), live transcript (about twelve
  seconds behind) and audio analysis (level, estimated tempo, spectrogram)
- notes: <http://127.0.0.1:3030> (read-only)

**Take control**: click, scroll, type and paste inside the live view (CAPTCHA, sign-in).
The agent is refused meanwhile and your keystrokes are not logged. Afterwards it acts with
whatever sessions you opened: sign out if you do not want that.

## Connect an agent

`install.sh` writes `mcp.json`. On the server:

```sh
claude --mcp-config ~/naivigator/mcp.json
```

From another computer, the MCP command is `ssh USER@SERVER <command> <args>` with the values
from `mcp.json`. Instructions for the agent: [AGENT.md](AGENT.md).

## Videos and checks

`naivigator video NAME -t 30` records into a note; add `-a` for tempo and spectrogram.
`python3 test.py` (service running) checks the whole chain.

## Limits and security

- Recording happens in real time and captures the whole browser screen.
- whisper only transcribes speech; music is described by numbers and a spectrogram, not heard.
- DRM content (Netflix, etc.) is not supported.
- Any local user of the server can drive the browser (port 9222).
- The agent browses from the server: it can reach local services there, and a malicious page
  may try to manipulate it. Keep an eye on it.
- The AppArmor profile allows user namespaces for Playwright's Chromium (a path under
  `/home`), so that its sandbox stays on.
