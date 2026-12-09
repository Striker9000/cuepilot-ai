"""
CuePilot.AI - default file locations.

Every tool reads and writes plain JSON files in the folder you run it from.
Change these constants, or pass the matching command-line flag, to point
CuePilot somewhere else. Nothing here should ever be a personal path.
"""

# Output of library_scanner.py (one dict per track: bpm, energy_score, key, ...)
LIBRARY_JSON = "library_data.json"

# Nested transition counts: {"track a.mp3": {"track b.mp3": 3, ...}, ...}
# Build it from your set history with:
#   python quick_mix_suggestor.py --build-transitions my_history.json
TRANSITIONS_JSON = "transitions.json"

# Cue points to write: [{"file_path": ..., "cue_points": [{"label", "time", "color"}]}]
CUE_MAP_JSON = "QuickMix_cuepoints.json"

# Where the exporters write Rekordbox / VirtualDJ / Traktor / CSV / crate files
EXPORT_DIR = "exports"

# Audio file types the scanner looks at
AUDIO_EXTENSIONS = [".mp3", ".wav", ".aiff", ".flac", ".ogg", ".m4a"]

# Max BPM change allowed between neighbors in a quick mix (8%)
BPM_TOLERANCE = 0.08
