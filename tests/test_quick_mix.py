"""Quick mix suggester on a tiny made-up library (no audio needed)."""
from quick_mix_suggestor import (extract_transition_pairs, nest_transitions,
                                 suggest_quick_mix)


def lib():
    # Fake tracks. BPM and energy are made up to make the scoring easy to follow.
    return [
        {"track": "a.mp3", "bpm": 100.0, "energy_score": 0.20},
        {"track": "b.mp3", "bpm": 101.0, "energy_score": 0.21},   # closest to a
        {"track": "c.mp3", "bpm": 104.0, "energy_score": 0.30},
        {"track": "d.mp3", "bpm": 106.0, "energy_score": 0.35},
        {"track": "e.mp3", "bpm": 140.0, "energy_score": 0.25},   # way outside 8% of a
        {"track": "f.mp3", "bpm": 103.0, "energy_score": 0.28},
        {"track": "g.mp3", "bpm": 105.0, "energy_score": 0.31},
        {"track": "h.mp3", "bpm": 102.0, "energy_score": 0.22},
    ]


def test_picks_closest_bpm_and_energy_without_history():
    mix = suggest_quick_mix(lib(), seed_track="a.mp3", track_count=3, transitions={})
    assert [t["track"] for t in mix[:2]] == ["a.mp3", "b.mp3"]


def test_history_beats_closeness():
    # I've played a -> d three times, so d should come next even though b is closer.
    transitions = {"a.mp3": {"d.mp3": 3}}
    mix = suggest_quick_mix(lib(), seed_track="a.mp3", track_count=3, transitions=transitions)
    assert mix[1]["track"] == "d.mp3"


def test_count_is_clamped_to_3_to_7_and_has_no_repeats():
    small = suggest_quick_mix(lib(), seed_track="a.mp3", track_count=1, transitions={})
    big = suggest_quick_mix(lib(), seed_track="a.mp3", track_count=50, transitions={})
    assert len(small) == 3
    assert len(big) <= 7
    names = [t["track"] for t in big]
    assert len(names) == len(set(names))


def test_bpm_jump_over_8_percent_is_never_picked_from_a():
    mix = suggest_quick_mix(lib(), seed_track="a.mp3", track_count=7, transitions={})
    assert "e.mp3" not in [t["track"] for t in mix]


def test_history_pairs_round_trip_to_nested_shape():
    history = [{"tracks": [{"track": "A.mp3"}, {"track": "B.mp3"}, {"track": "C.mp3"}]},
               {"tracks": [{"track": "A.mp3"}, {"track": "B.mp3"}]}]
    pairs = extract_transition_pairs(history)
    assert pairs[("a.mp3", "b.mp3")] == 2
    assert nest_transitions(pairs) == {"a.mp3": {"b.mp3": 2}, "b.mp3": {"c.mp3": 1}}
