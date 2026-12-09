#!/usr/bin/env python3
"""
CuePilot.AI - SHA1 Matcher
Calculates SHA1 hash of file paths to match Serato .storage files
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""
import os  # Provides functions for interacting with the operating system
import hashlib  # Provides hashing algorithms, including SHA1

def get_sha1_for_path(file_path):
    """
    Calculate the SHA1 hash for a file path in the same way Serato does
    
    Args:
        file_path: The path to the audio file
        
    Returns:
        str: The SHA1 hex digest that should match the .storage filename
    """
    # Normalize path for hashing (Serato uses forward slashes)
    normalized = os.path.abspath(file_path).replace("\\", "/").encode("utf-8")  # Convert file path to absolute, replace backslashes with forward slashes, and encode to UTF-8
    # Calculate SHA1 hash
    return hashlib.sha1(normalized).hexdigest()  # Return the SHA1 hash of the normalized path

def build_sha1_map(cue_map):
    """
    Build a mapping of SHA1 hashes to cue points for quick lookup
    
    Args:
        cue_map: List of tracks with cue points from QuickMix_cuepoints.json
        
    Returns:
        dict: Mapping of SHA1 hashes to corresponding cue points
    """
    sha1_map = {}  # Initialize an empty dictionary to store the mapping
    for track in cue_map:  # Iterate through each track in the cue map
        # Check if the track has a file_path
        if track.get("file_path"):
            # Generate the SHA1 hash
            sha1 = get_sha1_for_path(track["file_path"])  # Calculate SHA1 for the file path
            sha1_map[sha1] = track["cue_points"]  # Map the SHA1 hash to the cue points
        # If the track already has a SHA1 hash or track_id
        elif track.get("sha1"):
            sha1_map[track["sha1"]] = track["cue_points"]  # Map the existing SHA1 hash to the cue points
        elif track.get("track_id"):
            sha1_map[track["track_id"]] = track["cue_points"]  # Map the track ID to the cue points
    
    print(f"[✓] Built SHA1 map with {len(sha1_map)} tracks")  # Log the number of tracks in the SHA1 map
    return sha1_map  # Return the SHA1 map

def get_all_storage_files(folder_path):
    """
    Find all Serato .storage files in a directory and its subdirectories
    
    Args:
        folder_path: The path to search in
        
    Returns:
        list: List of paths to .storage files
    """
    storage_files = []  # Initialize an empty list to store .storage file paths
    for root, dirs, files in os.walk(folder_path):  # Walk through the directory and its subdirectories
        for file in files:  # Iterate through the files in the current directory
            if file.endswith(".storage"):  # Check if the file has a .storage extension
                storage_files.append(os.path.join(root, file))  # Add the full path of the .storage file to the list
    
    print(f"[✓] Found {len(storage_files)} .storage files")  # Log the number of .storage files found
    return storage_files  # Return the list of .storage file paths

def match_audio_file_to_storage(audio_path, storage_folder="_Serato_/.storage/"):
    """
    Find the corresponding .storage file for an audio file
    
    Args:
        audio_path: The path to the audio file
        storage_folder: The folder containing .storage files
        
    Returns:
        str: Path to the .storage file, or None if not found
    """
    sha1 = get_sha1_for_path(audio_path)  # Calculate the SHA1 hash for the audio file path
    storage_file = os.path.join(storage_folder, sha1 + ".storage")  # Construct the expected .storage file path
    
    if os.path.exists(storage_file):  # Check if the .storage file exists
        return storage_file  # Return the .storage file path
    
    print(f"[!] No .storage file found for {os.path.basename(audio_path)}")  # Log a warning if no .storage file is found
    return None  # Return None if no .storage file is found

def batch_match_audio_files(audio_folder, storage_folder="_Serato_/.storage/"):
    """
    Match multiple audio files to their storage files
    
    Args:
        audio_folder: Folder containing audio files
        storage_folder: Folder containing .storage files
        
    Returns:
        dict: Mapping of audio file paths to storage file paths
    """
    matches = {}  # Initialize an empty dictionary to store matches
    audio_extensions = [".mp3", ".wav", ".aiff", ".flac", ".ogg", ".m4a"]  # List of supported audio file extensions
    
    for root, dirs, files in os.walk(audio_folder):  # Walk through the audio folder and its subdirectories
        for file in files:  # Iterate through the files in the current directory
            if any(file.lower().endswith(ext) for ext in audio_extensions):  # Check if the file has a supported audio extension
                audio_path = os.path.join(root, file)  # Get the full path of the audio file
                storage_path = match_audio_file_to_storage(audio_path, storage_folder)  # Find the corresponding .storage file
                if storage_path:  # Check if a match is found
                    matches[audio_path] = storage_path  # Add the match to the dictionary
    
    print(f"[✓] Matched {len(matches)} audio files to storage files")  # Log the number of matches found
    return matches  # Return the dictionary of matches

# For testing
if __name__ == "__main__":
    # Example 1: Calculate SHA1 for a file path
    test_path = "/music/Artist - Track.mp3"  # Example audio file path (made up)
    sha1 = get_sha1_for_path(test_path)  # Calculate the SHA1 hash for the test path
    print(f"SHA1 for '{test_path}': {sha1}")  # Print the SHA1 hash
    
    # Example 2: Try to find storage files in _Serato_ folder
    serato_folder = "_Serato_/.storage/"  # Example folder containing .storage files
    if os.path.exists(serato_folder):  # Check if the folder exists
        storage_files = get_all_storage_files(serato_folder)  # Get all .storage files in the folder
        print(f"Found {len(storage_files)} storage files:")  # Print the number of .storage files found
        for i, file in enumerate(storage_files[:5], 1):  # Iterate through the first 5 .storage files
            print(f"  {i}. {os.path.basename(file)}")  # Print the file name
        if len(storage_files) > 5:  # Check if there are more than 5 .storage files
            print(f"  ... and {len(storage_files) - 5} more")  # Print the number of additional files
    else:
        print(f"No Serato folder found at: {serato_folder}")  # Print a warning if the folder is not found