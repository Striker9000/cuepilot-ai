# CuePilot.AI

A DJ library helper I built for my CSC370 Artificial Intelligence final project at the University of Advancing Technology (spring 2025). It got 100/100.

CuePilot listens to your tracks with librosa, guesses BPM, energy and a rough key, suggests short 3 to 7 track mixes based on what you've actually played back to back before, and writes cue points out for your DJ software.

- Demo video: https://youtu.be/eboR0eh7ND4
- Portfolio write-up (Objective 1 on my Boards page): https://tmaiconsultant.lovable.app/boards

![CuePilot main window, Set Builder and Cue Injector](docs/cuepilot_gui.png)

## Why I built it

I DJ, and a lot of prep time goes into stuff I do by ear: checking tempo, feeling out which songs have more push, remembering which transitions worked last time, and setting cues. I wanted to see how much of that a computer could take a first pass at, without replacing the software DJs already use. So everything CuePilot makes is meant to end up back in the DJ app.

## How it works

| File | What it does |
|---|---|
| `library_scanner.py` | Walks a folder and analyzes each track with librosa: beat tracking for BPM, mean RMS as an energy score, a dynamics ratio, and a chroma-based key guess. Saves `library_data.json`. |
| `quick_mix_suggestor.py` | Builds a 3 to 7 track mix from a seed track. Every candidate gets scored. Transitions I've played before score `count x 5`. Otherwise it's `10 - BPM gap - 10 x energy gap`, and anything more than 8% off in BPM is skipped. Picks the best next track one at a time. |
| `sha1_matcher.py` | Maps audio file paths to `.storage` file names using a SHA1 of the path. |
| `serato_storage_editor.py` | Reads and writes the cue block in those `.storage` files. |
| `cue_injector_gui.py` | Tkinter window: pick a folder, preview the matched cues, confirm, write them. Also exports Rekordbox XML. |
| `quick_mix_exporter.py` | Exports a track list with cues to Rekordbox XML, VirtualDJ XML, Traktor NML, CSV and a basic Serato crate. |
| `set_exporter_gui.py` | The "Perfect Set Builder" window: load a library, filter by BPM range, genre and length, order by an energy curve, export. |
| `main.py` | The launcher window that ties it together. |
| `config.py` | Default file names in one place. Every CLI tool also takes flags. |

The quick mix's history scoring needs a `transitions.json`. You can build one from a simple history file:

```json
[{"tracks": [{"track": "song a.mp3"}, {"track": "song b.mp3"}, {"track": "song c.mp3"}]}]
```

```
python quick_mix_suggestor.py --build-transitions my_history.json
```

## Results

This one doesn't have a benchmark number. It's a working tool, and the proof is the demo video and the grade (100/100 on the code deliverable, 50/50 on the tutorial video). The tests below check that the pieces do what they say on synthetic data.

What I'd honestly claim:
- It runs librosa analysis on a folder and stores BPM, an RMS energy score and a key guess per track.
- The quick mix suggester builds 3 to 7 track sets that prefer transitions from my past sets, then BPM and energy closeness, with an 8% BPM limit.
- It writes cue points out as Rekordbox XML, VirtualDJ, Traktor and CSV, plus its own cue block in `.storage` files (see the Serato note under limits).

## How to run

```
pip install -r requirements.txt

# 1. analyze a folder of music (writes library_data.json)
python library_scanner.py --folder path/to/music

# 2. (optional) turn your set history into transitions.json
python quick_mix_suggestor.py --build-transitions my_history.json

# 3. get a quick mix
python quick_mix_suggestor.py --seed "track name" --count 5

# the GUI
python main.py

# tests
python -m pytest -q
```

Tkinter ships with most Python installs. Drag and drop in the Cue Injector needs TkDND. Without it, use the Browse button.

## What changed since the graded version

The first commit (tag `csc370-submission`) is the code exactly as I turned it in, just renamed from the `- Copy.py` upload names. After that I fixed what broke on current libraries and made it easier to run:

- librosa 0.10+ returns tempo as an array, which broke the BPM rounding and the JSON export. Fixed.
- The multiprocessing scan passed a lambda to `Pool.map`, which can't be pickled. Fixed with `functools.partial`.
- The chroma key function existed but the scanner never called it. It's wired in now and saved as `key`.
- File names moved to `config.py`, and the CLI tools take `--library` / `--transitions` flags.
- Added `--build-transitions`, because nothing produced `transitions.json` in the shape the suggester reads.
- Added tests.

## What I learned

- I weighted my own history above the BPM math on purpose. If I've played A into B a bunch of times, that's a stronger signal than two numbers being close.
- RMS loudness isn't really "energy." A loud ballad and a loud banger can land on the same RMS. My later party-crate CNN project (also on the Boards page) went after that gap.
- Greedy picking (best next track, one at a time) is easy to build but can paint itself into a corner. My later genetic algorithm set builder scores the whole set at once to get around that.
- Audio libraries move. Coming back to this code, librosa had changed what `beat_track` returns and the scan broke. Pin your versions and keep a test that runs the analysis on a synthetic file.

## Limits (read these)

- **Serato cue writing is a prototype.** The injector writes a simple cue block of my own design (`"cue "`, a count, then position, color and label per cue) into `.storage` files matched by a SHA1 of the path. I tested that format against itself, not against Serato DJ, and I haven't confirmed Serato reads cues from it. Serato keeps its real cue points in tags inside the audio file (the Serato Markers2 tag), so writing that tag is the real fix. Back up your `_Serato_` folder before trying it. The Rekordbox XML export is the safer path today.
- **The key guess is rough.** It picks the pitch class with the most chroma energy. It doesn't decide major or minor, so it's not a Camelot code.
- **Energy is raw RMS.** The Low/Medium/High filter uses fixed cutoffs (0.33, 0.66), and most mastered songs have a mean RMS well under 0.66, so "High" rarely matches. Those cutoffs need to be rescaled to your library.
- **Some buttons are placeholders.** In the main window, Quick Mix, Set Slicer, Grid Alignment and Energy Folders just show "coming in the next update." The quick mix works from the command line. The trial and subscription text is cosmetic, there's no licensing code.
- **The Set Builder window doesn't read real history yet.** Its "Use Set History" loader only counts files and fills in empty sessions. The set itself is a sort by energy plus a duration fill.
- **The Serato crate export is simplified.** It writes one-byte lengths and UTF-8 paths, so long paths will break it, and it may not open in Serato.

## License

MIT. See `LICENSE`.
