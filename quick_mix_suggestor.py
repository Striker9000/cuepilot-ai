#!/usr/bin/env python3
"""
CuePilot.AI - Quick Mix Suggestor
Generates 3-7 track burst sets based on energy and history
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""
import os
import json
import random
from collections import Counter

from config import BPM_TOLERANCE, LIBRARY_JSON, TRANSITIONS_JSON

def load_library(path=LIBRARY_JSON):
    """
    Load library data from JSON
    
    Args:
        path: Path to the library data JSON file
        
    Returns:
        list: List of track data dictionaries
    """
    try:
        with open(path, 'r') as f:
            return json.load(f)  # Load the JSON data from the file
    except Exception as e:
        print(f"[!] Error loading library: {e}")  # Print error message if loading fails
        return []  # Return an empty list if an error occurs

def load_transitions(path=TRANSITIONS_JSON):
    """
    Load track transition data
    
    Args:
        path: Path to the transitions JSON file
        
    Returns:
        dict: Dictionary of track transitions
    """
    try:
        with open(path, 'r') as f:
            return json.load(f)  # Load the JSON data from the file
    except Exception as e:
        print(f"[!] Error loading transitions: {e}")  # Print error message if loading fails
        return {}  # Return an empty dictionary if an error occurs

def extract_transition_pairs(history):
    """
    Extract transition pairs from DJ history
    
    Args:
        history: List of history sessions
        
    Returns:
        dict: Dictionary of track transitions with counts
    """
    transitions = []  # Initialize an empty list for transitions
    for session in history:  # Iterate through each session in history
        tracks = session.get("tracks", [])  # Get the tracks from the session
        for i in range(1, len(tracks)):  # Iterate through track pairs
            prev_track = tracks[i - 1].get("track", "").lower()  # Get the previous track name
            curr_track = tracks[i].get("track", "").lower()  # Get the current track name
            transitions.append((prev_track, curr_track))  # Append the transition pair to the list
    
    transition_counts = Counter(transitions)  # Count occurrences of each transition pair
    return dict(transition_counts)  # Return the transition counts as a dictionary

def nest_transitions(pair_counts):
    """
    Turn {(a, b): count} into the {a: {b: count}} shape that find_next_track
    and transitions.json use (JSON can't store tuple keys).
    """
    nested = {}
    for (prev_track, curr_track), count in pair_counts.items():
        nested.setdefault(prev_track, {})[curr_track] = count
    return nested

def build_transitions_file(history_path, output_path=TRANSITIONS_JSON):
    """
    Read a set-history JSON ([{"tracks": [{"track": "a.mp3"}, ...]}, ...]),
    count every back-to-back pair, and save it as transitions.json.
    """
    with open(history_path, 'r', encoding='utf-8') as f:
        history = json.load(f)
    nested = nest_transitions(extract_transition_pairs(history))
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(nested, f, indent=2)
    print(f"[✓] Saved transitions for {len(nested)} tracks to {output_path}")
    return nested

def suggest_quick_mix(library=None, seed_track=None, energy="Any", track_count=5, transitions=None):
    """
    Suggest a quick mix of tracks
    
    Args:
        library: List of track data dictionaries
        seed_track: Starting track name or object
        energy: Energy level filter ("Low", "Medium", "High", "Any")
        track_count: Number of tracks to include (3-7)
        transitions: {track: {next_track: count}}; loaded from transitions.json if None
        
    Returns:
        list: List of selected tracks
    """
    # Load library if not provided
    if not library:
        library = load_library()  # Load the library data
    
    # Ensure valid track count
    track_count = max(3, min(7, track_count))  # Clamp track count between 3 and 7
    
    # Get transitions and track mapping
    if transitions is None:
        transitions = load_transitions()  # Load transition data
    track_map = {track.get("track", "").lower(): track for track in library}  # Create a mapping of track names to track objects
    
    # Apply energy filter
    filtered_tracks = []  # Initialize an empty list for filtered tracks
    for track in library:  # Iterate through each track in the library
        energy_score = track.get("energy_score", 0.5)  # Get the energy score of the track
        
        if energy == "Low" and energy_score < 0.33:  # Filter for low energy tracks
            filtered_tracks.append(track)
        elif energy == "Medium" and 0.33 <= energy_score < 0.66:  # Filter for medium energy tracks
            filtered_tracks.append(track)
        elif energy == "High" and energy_score >= 0.66:  # Filter for high energy tracks
            filtered_tracks.append(track)
        elif energy == "Any":  # Include all tracks if energy is "Any"
            filtered_tracks.append(track)
    
    # Handle no tracks after filter
    if not filtered_tracks:
        print("[!] No tracks match the energy filter")  # Print error message if no tracks match the filter
        return []  # Return an empty list
    
    # Start with seed track or random track
    mix_set = []  # Initialize an empty list for the mix set
    current_track = None  # Initialize the current track
    
    if seed_track:  # Check if a seed track is provided
        if isinstance(seed_track, str):  # If seed track is a string
            # Find by name
            seed_name = seed_track.lower()  # Convert seed track name to lowercase
            for track in filtered_tracks:  # Iterate through filtered tracks
                if seed_name in track.get("track", "").lower():  # Check if seed name matches track name
                    current_track = track  # Set the current track
                    mix_set.append(track)  # Add the track to the mix set
                    break
        elif isinstance(seed_track, dict):  # If seed track is already a track object
            # Already a track object
            current_track = seed_track  # Set the current track
            mix_set.append(seed_track)  # Add the track to the mix set
    
    # If no seed track found, pick random
    if not current_track:
        current_track = random.choice(filtered_tracks)  # Pick a random track from filtered tracks
        mix_set.append(current_track)  # Add the track to the mix set
    
    # Build the set
    while len(mix_set) < track_count:  # Continue until the mix set reaches the desired track count
        next_track = find_next_track(current_track, filtered_tracks, mix_set, transitions, track_map)  # Find the next track
        if next_track:
            mix_set.append(next_track)  # Add the next track to the mix set
            current_track = next_track  # Update the current track
        else:
            # Can't find suitable next track
            break
    
    return mix_set  # Return the mix set

def find_next_track(current_track, available_tracks, already_selected, transitions, track_map):
    """
    Find the next track in a mix based on historical transitions or compatibility
    
    Args:
        current_track: The current track in the mix
        available_tracks: List of available tracks to choose from
        already_selected: Tracks already in the mix
        transitions: Dictionary of historical track transitions
        track_map: Dictionary mapping track names to track objects
        
    Returns:
        dict: Next track to add
    """
    candidates = []  # Initialize an empty list for candidates
    
    # Look for historical transitions first
    if transitions:
        current_name = current_track.get("track", "").lower()  # Get the current track name
        if current_name in transitions:
            # Historical transitions exist
            for next_name, count in sorted(transitions[current_name].items(), key=lambda x: x[1], reverse=True):  # Sort transitions by count
                if next_name in track_map:  # Check if the next track name exists in the track map
                    next_track = track_map[next_name]  # Get the next track object
                    if next_track not in already_selected:  # Check if the next track is not already selected
                        # Score based on transition count
                        score = count * 5  # Calculate the score based on transition count
                        candidates.append((next_track, score))  # Add the candidate to the list
    
    # Add compatible tracks by BPM and energy
    current_bpm = current_track.get("bpm", 120)  # Get the BPM of the current track
    current_energy = current_track.get("energy_score", 0.5)  # Get the energy score of the current track
    
    for track in available_tracks:  # Iterate through available tracks
        if track in already_selected:  # Skip tracks that are already selected
            continue
            
        bpm = track.get("bpm", 120)  # Get the BPM of the track
        energy = track.get("energy_score", 0.5)  # Get the energy score of the track
        
        # Skip if BPM is too different (greater than ±8%)
        if abs(bpm - current_bpm) / current_bpm > BPM_TOLERANCE:  # Check if BPM difference is too large
            continue
            
        # Score based on BPM and energy compatibility
        bpm_diff = abs(bpm - current_bpm)  # Calculate BPM difference
        energy_diff = abs(energy - current_energy)  # Calculate energy difference
        
        # Check if already a candidate
        for i, (candidate, _) in enumerate(candidates):  # Iterate through existing candidates
            if candidate.get("track") == track.get("track"):  # Check if the track is already a candidate
                # Already a candidate
                break
        else:
            # Not already a candidate
            # Higher score = better match (lower BPM difference)
            score = 10 - bpm_diff - energy_diff * 10  # Calculate the score based on BPM and energy differences
            candidates.append((track, score))  # Add the candidate to the list
    
    # Sort candidates by score
    candidates.sort(key=lambda x: x[1], reverse=True)  # Sort candidates by score in descending order
    
    # Return the best candidate
    if candidates:
        return candidates[0][0]  # Return the track with the highest score
    
    # If no candidates, return a compatible but random track
    compatible_tracks = [t for t in available_tracks 
                        if t not in already_selected and 
                        abs(t.get("bpm", 120) - current_bpm) / current_bpm <= 0.1]  # Filter compatible tracks
    
    if compatible_tracks:
        return random.choice(compatible_tracks)  # Return a random track from compatible tracks if no candidates are found
    
    return None  # Return None if no suitable track is found

# Function to get track suggestions in a user-friendly format
def get_track_suggestions(seed_track=None, energy="Any", track_count=5,
                          library_path=LIBRARY_JSON, transitions_path=TRANSITIONS_JSON):
    """
    User-friendly function to get track suggestions
    
    Args:
        seed_track: Starting track name
        energy: Energy level ("Low", "Medium", "High", "Any")
        track_count: Number of tracks to suggest
        
    Returns:
        list: List of formatted track information for display
    """
    library = load_library(library_path)  # Load the track library
    transitions = load_transitions(transitions_path)  # Load past-set transitions (empty if missing)
    suggested_tracks = suggest_quick_mix(library, seed_track, energy, track_count, transitions)  # Generate a quick mix
    
    # Format the suggested tracks for display
    formatted_suggestions = []
    for i, track in enumerate(suggested_tracks, 1):  # Enumerate the suggested tracks starting from 1
        title = track.get("title", track.get("track", "Unknown"))  # Get the track title or fallback to "Unknown"
        artist = track.get("artist", "Unknown")  # Get the artist name or fallback to "Unknown"
        bpm = track.get("bpm", 0)  # Get the BPM or fallback to 0
        energy = track.get("energy_score", 0)  # Get the energy score or fallback to 0
        
        # Append formatted track information to the list
        formatted_suggestions.append({
            "position": i,  # Track position in the mix
            "title": title,  # Track title
            "artist": artist,  # Artist name
            "bpm": bpm,  # BPM of the track
            "energy": energy,  # Energy score of the track
            "original_data": track  # Original track data
        })
    
    return formatted_suggestions  # Return the formatted suggestions

# Function to display the quick mix suggestions in the console
def display_quick_mix(suggested_tracks):
    """Print the suggested quick mix to console"""
    print("\n🔥 Quick Mix Suggestion:")  # Print header
    print("=" * 50)  # Print a separator line
    
    for i, track in enumerate(suggested_tracks, 1):  # Enumerate the suggested tracks starting from 1
        title = track.get("title", track.get("track", "Unknown"))  # Get the track title or fallback to "Unknown"
        artist = track.get("artist", "Unknown")  # Get the artist name or fallback to "Unknown"
        bpm = track.get("bpm", 0)  # Get the BPM or fallback to 0
        energy = track.get("energy_score", 0)  # Get the energy score or fallback to 0
        
        # Print the track details in a formatted way
        print(f"{i}. {artist} - {title} ({bpm:.1f} BPM, Energy: {energy:.2f})")
    
    print("=" * 50)  # Print a closing separator line

# For testing
if __name__ == "__main__":
    # Test with command line arguments
    import argparse
    
    parser = argparse.ArgumentParser(description="CuePilot.AI Quick Mix Suggestor")  # Create argument parser
    parser.add_argument("--seed", help="Seed track name", default=None)  # Add seed track argument
    parser.add_argument("--energy", choices=["Low", "Medium", "High", "Any"], default="Any")  # Add energy level argument
    parser.add_argument("--count", type=int, choices=range(3, 8), default=5)  # Add track count argument
    parser.add_argument("--library", default=LIBRARY_JSON, help="library JSON from library_scanner.py")
    parser.add_argument("--transitions", default=TRANSITIONS_JSON, help="transition counts JSON")
    parser.add_argument("--build-transitions", metavar="HISTORY_JSON",
                        help="build the transitions file from a set-history JSON, then exit")
    
    args = parser.parse_args()  # Parse command line arguments

    if args.build_transitions:
        build_transitions_file(args.build_transitions, args.transitions)
        raise SystemExit(0)
    
    # Get suggestions
    suggestions = get_track_suggestions(args.seed, args.energy, args.count,
                                        args.library, args.transitions)  # Generate track suggestions
    
    # Display
    if suggestions:
        display_quick_mix(suggestions)  # Display the suggestions
    else:
        print("[!] Couldn't generate a quick mix. Try adjusting parameters or loading a library.")  # Print error message if no suggestions are generated