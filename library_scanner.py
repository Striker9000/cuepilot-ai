#!/usr/bin/env python3
"""
CuePilot.AI - Library Scanner
Analyzes MP3s for BPM, duration, energy level and other metadata
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""

# Import necessary modules
import os  # Provides functions for interacting with the operating system
import json  # Module for working with JSON data
import librosa  # Library for audio and music analysis
import numpy as np  # Library for numerical computations
import multiprocessing  # Module for parallel processing
import traceback  # Provides utilities for error handling and stack traces
from functools import partial  # Picklable stand-in for a lambda (needed by multiprocessing)

from config import AUDIO_EXTENSIONS, LIBRARY_JSON

KEY_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# Try importing the eyed3 library for extracting MP3 tags
try:
    import eyed3  # Library for reading and editing MP3 metadata
except ImportError:
    print("[!] eyed3 not found, tag extraction will be limited")  # Print a warning if eyed3 is not installed

# Function to analyze a single audio track
def analyze_track(file_path, skip_audio_analysis=False):
    """
    Analyze a track for BPM, duration, energy score, etc.
    
    Args:
        file_path: Path to the audio file
        skip_audio_analysis: Skip librosa analysis (use only tags)
        
    Returns:
        dict: Track information and analysis results
    """
    try:
        # Initialize a dictionary to store track information
        track_info = {
            "track": os.path.basename(file_path),  # Extract the filename
            "file_path": os.path.abspath(file_path),  # Get the absolute file path
        }
        
        # Extract tags from the file if eyed3 is available
        try:
            if 'eyed3' in globals():  # Check if eyed3 is imported
                audiofile = eyed3.load(file_path)  # Load the audio file
                if audiofile and audiofile.tag:  # Check if tags are available
                    track_info["artist"] = str(audiofile.tag.artist) if audiofile.tag.artist else "Unknown"  # Extract artist
                    track_info["title"] = str(audiofile.tag.title) if audiofile.tag.title else "Unknown"  # Extract title
                    track_info["album"] = str(audiofile.tag.album) if audiofile.tag.album else "Unknown"  # Extract album
                    track_info["genre"] = str(audiofile.tag.genre) if audiofile.tag.genre else "Unknown"  # Extract genre
                    track_info["bpm_tag"] = audiofile.tag.bpm if audiofile.tag.bpm else None  # Extract BPM from tags
        except Exception as e:
            print(f"[!] Error extracting tags from {file_path}: {e}")  # Print error if tag extraction fails
        
        # Skip audio analysis if requested
        if skip_audio_analysis:
            return track_info  # Return only the tag information
        
        # Load the audio file with librosa
        print(f"[🎵] Analyzing: {os.path.basename(file_path)}")  # Log the file being analyzed
        y, sr = librosa.load(file_path, mono=True, duration=120)  # Load up to 2 minutes of audio in mono
        
        # Get the duration of the audio
        duration = librosa.get_duration(y=y, sr=sr)  # Calculate duration
        track_info["duration"] = round(duration, 2)  # Round and store the duration
        
        # Get the BPM (tempo) of the audio
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)  # Analyze tempo and beats
        # librosa >= 0.10 returns tempo as a 1-element array, so pull the number out
        track_info["bpm"] = round(float(np.atleast_1d(tempo)[0]), 2)  # Round and store the BPM
        
        # Calculate the energy score using RMS (Root Mean Square)
        rms = librosa.feature.rms(y=y)[0]  # Compute RMS energy
        track_info["energy_score"] = round(float(np.mean(rms)), 3)  # Store the average RMS energy
        
        # Calculate additional metrics
        track_info["beats"] = len(beats)  # Store the number of beats

        # Rough key guess from chroma (strongest pitch class, no major/minor)
        track_info["key"] = estimate_key(y, sr)
        
        # Calculate dynamics (ratio of max RMS to average RMS)
        if len(rms) > 0:
            track_info["dynamics"] = round(float(np.max(rms) / (np.mean(rms) + 0.0001)), 2)  # Avoid division by zero
        else:
            track_info["dynamics"] = 1.0  # Default dynamics value if RMS is empty
            
        return track_info  # Return the track information

    except Exception as e:
        print(f"[!] Error analyzing {file_path}: {e}")  # Print error if analysis fails
        traceback.print_exc()  # Print the stack trace for debugging
        return {"track": os.path.basename(file_path), "error": str(e)}  # Return error information

# Function to scan a folder for audio files and analyze them
def scan_folder(folder_path, extensions=None, skip_audio_analysis=False, use_multiprocessing=False):
    """
    Scan a folder for audio files and analyze them
    
    Args:
        folder_path: Path to the folder
        extensions: List of allowed file extensions
        skip_audio_analysis: Only extract tags, don't analyze audio
        use_multiprocessing: Use multiple cores for faster scanning
        
    Returns:
        list: List of track information dictionaries
    """
    if extensions is None:
        extensions = AUDIO_EXTENSIONS  # Default audio file extensions (see config.py)
        
    audio_files = []  # List to store audio file paths
    # Find all audio files in the folder
    for root, _, files in os.walk(folder_path):  # Walk through the folder
        for file in files:  # Iterate through files
            if any(file.lower().endswith(ext) for ext in extensions):  # Check file extension
                audio_files.append(os.path.join(root, file))  # Add file to the list
    
    print(f" Found {len(audio_files)} audio files in {folder_path}")  # Log the number of files found
    
    # Analyze each file
    track_info_list = []  # List to store track information
    if use_multiprocessing and len(audio_files) > 10:  # Use multiprocessing for large libraries
        pool = multiprocessing.Pool()  # Create a pool of worker processes
        analyze_func = partial(analyze_track, skip_audio_analysis=skip_audio_analysis)  # A lambda can't be pickled
        track_info_list = pool.map(analyze_func, audio_files)  # Map the function to the files
        pool.close()  # Close the pool
        pool.join()  # Wait for all processes to finish
    else:
        # Sequential processing
        for file_path in audio_files:  # Iterate through audio files
            track_info = analyze_track(file_path, skip_audio_analysis)  # Analyze the file
            if track_info:
                track_info_list.append(track_info)  # Add the result to the list
    
    return track_info_list  # Return the list of track information

# Function to export track information to a JSON file
def export_to_json(track_info_list, output_path=LIBRARY_JSON):
    """
    Export track info to JSON
    
    Args:
        track_info_list: List of track information dictionaries
        output_path: Path to save the JSON file
        
    Returns:
        bool: True if successful
    """
    try:
        with open(output_path, 'w') as f:  # Open the output file in write mode
            json.dump(track_info_list, f, indent=2)  # Write the track information as JSON
        print(f"[✓] Exported {len(track_info_list)} tracks to {output_path}")  # Log success
        return True  # Return success
    except Exception as e:
        print(f"[!] Error exporting to JSON: {e}")  # Print error if export fails
        return False  # Return failure

# Key estimate from audio that's already loaded
def estimate_key(y, sr):
    """
    Very rough key estimate: the pitch class with the most chroma energy.

    This is a tonal-center guess, not a full key detector. It doesn't decide
    major vs minor, so treat it as a hint, not a Camelot code.
    """
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)  # Compute chroma features
    return KEY_NAMES[int(np.argmax(np.mean(chroma, axis=1)))]


# Function to detect the musical key of a track
def detect_key(file_path):
    """
    Detect musical key of a track using librosa
    
    Args:
        file_path: Path to the audio file
        
    Returns:
        str: Detected key
    """
    try:
        y, sr = librosa.load(file_path, mono=True, duration=60)  # Load up to 60 seconds of audio in mono
        return estimate_key(y, sr)  # Strongest pitch class
    except Exception as e:
        print(f"[!] Error detecting key: {e}")  # Print error if key detection fails
        return "Unknown"  # Return "Unknown" if detection fails

# Function to find the first energy drop in a track
def find_energy_drop(file_path):
    """
    Find the first energy drop in a track
    
    Args:
        file_path: Path to the audio file
        
    Returns:
        float: Time of the first drop in seconds
    """
    try:
        y, sr = librosa.load(file_path, mono=True)  # Load the audio file in mono
        
        # Calculate RMS energy
        hop_length = 512  # Number of samples between successive frames
        frame_length = 2048  # Length of each frame
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]  # Compute RMS energy
        
        # Find significant increases in energy
        energy_diff = np.diff(rms)  # Calculate the difference between consecutive RMS values
        
        # Get beat frames for reference
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop_length)  # Analyze tempo and beats
        
        # Find the first peak that's greater than the threshold after 15 seconds
        # (avoiding intro noise)
        min_frame = int(15 * sr / hop_length)  # 15 second mark
        threshold = np.std(energy_diff) * 2.5  # Threshold based on energy variance
        
        candidate_frames = []  # List to store candidate frames
        for i in range(min_frame, len(energy_diff)):  # Iterate through energy differences
            if energy_diff[i] > threshold:  # Check if the difference exceeds the threshold
                # Look for several consecutive high values
                if sum(energy_diff[i:i+5] > threshold / 2) >= 3:  # Check for consecutive high values
                    candidate_frames.append(i)  # Add the frame to the list
                    break  # Stop after finding the first drop
        
        if candidate_frames:  # Check if any candidate frames were found
            drop_time = librosa.frames_to_time(candidate_frames[0], sr=sr, hop_length=hop_length)  # Convert frame to time
            return drop_time  # Return the time of the first drop
        else:
            return None  # Return None if no drop was found
            
    except Exception as e:
        print(f"[!] Error finding drop: {e}")  # Print error if drop detection fails
        return None  # Return None if detection fails

# Main entry point for testing
if __name__ == "__main__":
    import argparse  # Module for parsing command-line arguments
    
    parser = argparse.ArgumentParser(description="CuePilot.AI Library Scanner")  # Create argument parser
    parser.add_argument("--folder", "-f", help="Folder to scan", required=True)  # Add folder argument
    parser.add_argument("--output", "-o", help="Output JSON file", default=LIBRARY_JSON)  # Add output argument
    parser.add_argument("--tags-only", "-t", action="store_true", help="Extract tags only, skip audio analysis")  # Add tags-only flag
    parser.add_argument("--multiprocessing", "-m", action="store_true", help="Use multiprocessing")  # Add multiprocessing flag
    
    args = parser.parse_args()  # Parse command-line arguments
    
    track_info_list = scan_folder(
        args.folder,  # Folder to scan
        skip_audio_analysis=args.tags_only,  # Skip audio analysis if specified
        use_multiprocessing=args.multiprocessing  # Use multiprocessing if specified
    )
    
    if track_info_list:
        export_to_json(track_info_list, args.output)  # Export the results to JSON