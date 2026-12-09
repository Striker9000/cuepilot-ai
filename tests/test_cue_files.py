"""Cue block writer, SHA1 matcher and Rekordbox export, all on temp files."""
import hashlib
import os
import xml.etree.ElementTree as ET

from quick_mix_exporter import export_to_rekordbox_xml
from serato_storage_editor import extract_cues_from_storage, inject_cues_into_storage
from sha1_matcher import build_sha1_map, get_sha1_for_path

CUES = [{"label": "DROP", "time": 30.0, "color": 1},
        {"label": "8_BEATS_BACK", "time": 27.0, "color": 2}]


def test_cue_block_round_trip(tmp_path):
    f = tmp_path / "demo.storage"
    f.write_bytes(b"vrsn" + b"\x00" * 300)          # fake file, just needs the marker
    assert inject_cues_into_storage(str(f), CUES)
    assert extract_cues_from_storage(str(f)) == CUES


def test_second_injection_replaces_the_first(tmp_path):
    f = tmp_path / "demo.storage"
    f.write_bytes(b"vrsn" + b"\x00" * 300)
    inject_cues_into_storage(str(f), CUES)
    inject_cues_into_storage(str(f), CUES[:1])
    assert extract_cues_from_storage(str(f)) == CUES[:1]


def test_sha1_uses_forward_slash_absolute_path(tmp_path):
    p = str(tmp_path / "Artist - Track.mp3")
    expected = hashlib.sha1(os.path.abspath(p).replace("\\", "/").encode("utf-8")).hexdigest()
    assert get_sha1_for_path(p) == expected
    assert build_sha1_map([{"file_path": p, "cue_points": CUES}]) == {expected: CUES}


def test_rekordbox_xml_has_one_position_mark_per_cue(tmp_path):
    out = tmp_path / "rekordbox.xml"
    tracks = [{"track": "Fake Track", "file_path": "music/fake.mp3", "cue_points": CUES}]
    assert export_to_rekordbox_xml(tracks, str(out))
    track = ET.parse(out).getroot().find("COLLECTION/TRACK")
    assert track.get("Location") == "file://music/fake.mp3"
    assert [m.get("Name") for m in track.findall("POSITION_MARK")] == ["DROP", "8_BEATS_BACK"]
