# Explainer video workspace

Video-editing setup for the Husker Gaming Center explainer. Everything is installed **inside this folder** (no Homebrew or admin rights needed).

## Start here

Run this at the start of every terminal session:

```bash
cd "/Users/nm/Documents/JOUR 304/NooraMohamed.github.io/Expaliner video"
source env.sh
```

It puts the local tools on your PATH and tells HyperFrames where ffmpeg/ffprobe are.

## What's installed

| Tool | Version | Used for | Where |
|---|---|---|---|
| Node.js | 26.14 (LTS) | Runs HyperFrames | `.tools/node` |
| HyperFrames | 0.10.20 | Motion graphics: write HTML, render MP4 | `motion/` |
| ffmpeg / ffprobe | 7.1 / 4.4 | Cutting, converting, encoding, frame grabs | `.tools/ffmpeg`, `.tools/ffprobe` |
| yt-dlp | 2025.10.14 | Downloading reference videos | `.tools/venv` |
| faster-whisper | latest | Transcription (Whisper models) | `.tools/venv` |

`.tools/` and `node_modules/` are git-ignored. If the folder is moved, re-run `source env.sh`.

## Folder map

| Path | Contents |
|---|---|
| `*.MOV`, `*.mov` | Your raw footage (the long `7c69f4…mov` is the narrated voiceover) |
| `links/` | Downloaded reference videos (`Download*.mp4`) |
| `reference/` | Reference-frame tagger (see below) |
| `transcripts/` | Whisper output (`.txt`, `.srt`, word-timed `.json`) |
| `motion/explainer/` | HyperFrames project for motion graphics |
| `transcribe.py` | Transcription script |
| `env.sh` | Environment setup |

## Common tasks

**Transcribe a clip** (`small.en` is more accurate than `base.en`, a bit slower):

```bash
python transcribe.py "<video file>" small.en
```

Clips with no speech produce empty files. That's expected for b-roll.

**Download a reference video:**

```bash
yt-dlp -f "mp4" -o "links/%(title)s.%(ext)s" "<url>"
```

**Grab one frame per second** (the tagger reads `reference/frames/<name>/`):

```bash
mkdir -p reference/frames/ref4
ffmpeg -i "links/<file>.mp4" -vf "fps=1,scale=480:-2" -q:v 4 reference/frames/ref4/%04d.jpg
```

**Cut or convert with ffmpeg:**

```bash
ffmpeg -ss 00:00:05 -to 00:00:12 -i input.MOV -c copy trimmed.mov     # fast trim
ffmpeg -i input.MOV -c:v libx264 -crf 20 -c:a aac output.mp4          # to MP4
```

**Motion graphics with HyperFrames:**

```bash
cd motion/explainer
npm run dev       # live preview in the browser
npm run check     # lint + validate
npm run render    # render to MP4
```

Use the word-level timings in `transcripts/*.json` to time captions and animations to the voiceover.

## Reference tagger

Shows one frame per second of each reference video. Mark each frame 👍 (emulate) or 👎 (avoid), with an optional note on why.

```bash
python reference/server.py
```

Open <http://localhost:8765>. Votes save automatically to `reference/votes.json`. Share that file to show what a good vs. bad example looks like.

## Known issues

- **Low memory:** this Mac has 8 GB RAM. `hyperframes doctor` warns that long renders may fail. Close other apps before rendering.
- **Transcription errors:** check names and numbers by ear (e.g. "pass ticket" came out as "past ticket"; "on campus" as "in campus").
- **ffprobe is 4.4**, older than ffmpeg 7.1. It's fine for probing, but `hyperframes doctor` notes loudness numbers are only comparable on ffmpeg 8.0.1.
- **Voting data is only as good as the notes:** the tagger doesn't ship any votes yet.
