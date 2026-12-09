#!/usr/bin/env python3
"""
CuePilot.AI - Quick Mix Exporter
Exports Rekordbox XML playlists and Serato crates from cue data
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""

# Import necessary modules
import os  # For file and directory operations
import xml.etree.ElementTree as ET  # For creating and manipulating XML files
import json  # For handling JSON data
import shutil  # For file operations like copying
import datetime  # For working with dates and times

from config import CUE_MAP_JSON, EXPORT_DIR

# Function to export tracks to Rekordbox XML format
def export_to_rekordbox_xml(tracks, output_path="rekordbox.xml"):
    """
    Export track list with cue points to Rekordbox XML format
    
    Args:
        tracks: List of tracks with cue points
        output_path: Path to save the XML file
        
    Returns:
        bool: True if successful
    """
    try:
        # Create the root element of the XML
        root = ET.Element("DJ_PLAYLISTS", {"Version": "1.0.0"})
        
        # Add a PRODUCT element with metadata about the exporter
        product = ET.SubElement(root, "PRODUCT", {
            "Name": "CuePilot.AI",
            "Version": "0.9.0",
            "Company": "AphoticGRP"
        })
        
        # Create a COLLECTION element to store track details
        collection = ET.SubElement(root, "COLLECTION", {"Entries": str(len(tracks))})
        
        # Create a PLAYLISTS element to organize playlists
        playlists = ET.SubElement(root, "PLAYLISTS")
        root_playlist = ET.SubElement(playlists, "NODE", {
            "Name": "ROOT",  # Root node for playlists
            "Type": "0"  # Type 0 indicates a folder
        })
        
        # Create a playlist node with a dynamic name based on the current date
        playlist = ET.SubElement(root_playlist, "NODE", {
            "Name": f"CuePilot.AI Mix {datetime.datetime.now().strftime('%Y-%m-%d')}",  # Set playlist name with the current date
            "Type": "1",  # Type 1 indicates a playlist
            "KeyType": "0"  # KeyType 0 indicates no specific key
        })
        
        # Initialize a dictionary to map track names to their IDs
        track_ids = {}
        
        # Iterate over the tracks to add them to the collection and playlist
        for i, track_data in enumerate(tracks, 1):  # Loop through tracks with a 1-based index
            track_id = str(i)  # Assign a unique ID to each track
            track_ids[track_data.get("track", "")] = track_id  # Map track name to ID
            
            # Extract track properties
            track_name = track_data.get("track", "")  # Get the track name or default to an empty string
            file_path = track_data.get("file_path", "")  # Get the file path or default to an empty string
            cue_points = track_data.get("cue_points", [])  # Get the list of cue points or default to an empty list
            
            # Normalize file path for Rekordbox compatibility
            file_path = file_path.replace("\\", "/")  # Replace backslashes with forward slashes
            if not file_path.startswith("file://"):  # Check if the path starts with "file://"
                file_path = "file://" + file_path  # Prepend "file://" if missing
            
            # Create a TRACK element in the collection
            track_el = ET.SubElement(collection, "TRACK", {
                "TrackID": track_id,  # Set the unique track ID
                "Name": track_name,  # Set the track name
                "Location": file_path  # Set the normalized file path
            })
            
            # Add cue points as POSITION_MARK elements
            for j, cue in enumerate(cue_points):  # Loop through cue points with a 0-based index
                cue_label = cue.get("label", f"Cue {j+1}")  # Get the cue label or default to "Cue {index+1}"
                cue_time = cue.get("time", 0)  # Get the cue time in seconds or default to 0
                cue_color = cue.get("color", 0)  # Get the cue color or default to 0
                
                # Add a POSITION_MARK element for each cue point
                ET.SubElement(track_el, "POSITION_MARK", {
                    "Name": cue_label,  # Set the cue label
                    "Type": "0",  # Type 0 indicates a cue point
                    "Start": str(cue_time),  # Set the cue start time as a string
                    "Num": str(j % 8)  # Set the hot cue number (0-7) using modulo
                })
            
            # Add the track to the playlist
            ET.SubElement(playlist, "TRACK", {
                "Key": track_id  # Reference the track by its ID
            })
        
        # Create the XML tree structure
        tree = ET.ElementTree(root)
        
        # Write the XML to a file with proper encoding and declaration
        with open(output_path, 'wb') as f:
            f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')  # Add XML declaration
            tree.write(f, encoding='utf-8')  # Write the XML content
        
        # Print success message
        print(f"[✓] Exported {len(tracks)} tracks to Rekordbox XML: {output_path}")
        return True  # Return True to indicate success
        
    except Exception as e:
        # Print error message and traceback if an exception occurs
        print(f"[!] Error exporting to Rekordbox XML: {e}")
        import traceback
        traceback.print_exc()
        return False  # Return False to indicate failure

# Function to export tracks to Serato crate format
def export_serato_crate(tracks, output_folder="_Serato_/Subcrates", crate_name="CuePilot_AI"):
    """
    Export a Serato crate file
    
    Args:
        tracks: List of track objects
        output_folder: Folder to save the crate file
        crate_name: Name of the crate file
        
    Returns:
        bool: True if successful
    """
    try:
        # Ensure output folder exists
        os.makedirs(output_folder, exist_ok=True)
        
        # Create crate file path
        crate_path = os.path.join(output_folder, f"{crate_name}.crate")
        
        # Serato crates are binary files
        # This is a simplified implementation
        with open(crate_path, 'wb') as f:
            # Write crate header
            f.write(b'vrsn\x00\x00\x00\x01\x00\x00\x00\x01')
            f.write(b'osrt\x00\x00\x00\x01\x00\x00\x00\x00')
            
            # Track count
            f.write(b'tvcn\x00\x00\x00\x01\x00\x00\x00')
            f.write(bytes([len(tracks)]))
            
            # Write each track path
            for track in tracks:
                if "file_path" in track:
                    path = track["file_path"].encode('utf-8')
                    f.write(b'ptrk\x00\x00\x00\x01\x00\x00\x00')
                    f.write(bytes([len(path)]))
                    f.write(path)
        
        print(f"[✓] Exported Serato crate: {crate_path}")
        return True
        
    except Exception as e:
        print(f"[!] Error exporting Serato crate: {e}")
        return False

# Function to export tracks to VirtualDJ playlist XML format
def export_virtualdj_playlist(tracks, output_path="CuePilot_AI.xml"):
    """
    Export tracks to VirtualDJ playlist XML format
    
    Args:
        tracks: List of track objects
        output_path: Path to save the XML file
        
    Returns:
        bool: True if successful
    """
    try:
        # Create the root element
        root = ET.Element("VirtualDJ_Database", {"Version": "8.0"})
        
        # Create PLAYLIST element
        playlist = ET.SubElement(root, "PLAYLIST", {"Name": "CuePilot.AI Mix"})
        
        # Add tracks to playlist
        for track in tracks:
            file_path = track.get("file_path", "")
            
            # Create track element
            track_el = ET.SubElement(playlist, "ENTRY", {
                "FilePath": file_path
            })
            
            # Add cue points if available
            if "cue_points" in track:
                for cue in track["cue_points"]:
                    cue_label = cue.get("label", "Cue")
                    cue_time = cue.get("time", 0)
                    
                    ET.SubElement(track_el, "CUE", {
                        "Name": cue_label,
                        "Time": str(cue_time)
                    })
        
        # Create XML tree and write to file
        tree = ET.ElementTree(root)
        
        # Write with XML declaration
        with open(output_path, 'wb') as f:
            f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
            tree.write(f, encoding='utf-8')
        
        print(f"[✓] Exported VirtualDJ playlist: {output_path}")
        return True
        
    except Exception as e:
        print(f"[!] Error exporting VirtualDJ playlist: {e}")
        return False

# Function to export tracks to Traktor NML format
def export_traktor_nml(tracks, output_path="CuePilot_AI.nml"):
    """
    Export tracks to Traktor NML format
    
    Args:
        tracks: List of track objects
        output_path: Path to save the NML file
        
    Returns:
        bool: True if successful
    """
    try:
        # Create root element
        root = ET.Element("NML", {"VERSION": "19"})
        
        # Create collection element
        collection = ET.SubElement(root, "COLLECTION")
        
        # Add entry for each track
        for track in tracks:
            file_path = track.get("file_path", "")
            track_name = track.get("track", os.path.basename(file_path))
            
            entry = ET.SubElement(collection, "ENTRY")
            
            # Location info
            location = ET.SubElement(entry, "LOCATION", {
                "DIR": os.path.dirname(file_path).replace("\\", "/") + "/",
                "FILE": os.path.basename(file_path),
                "VOLUME": file_path.split(":")[0] if ":" in file_path else "/"
            })
            
            # Track info
            ET.SubElement(entry, "INFO", {
                "TITLE": track_name,
                "ARTIST": track.get("artist", "Unknown"),
                "IMPORT_DATE": datetime.datetime.now().strftime('%Y/%m/%d')
            })
            
            # Cue points
            if "cue_points" in track:
                cue_list = ET.SubElement(entry, "CUE_V2")
                for i, cue in enumerate(track["cue_points"]):
                    cue_label = cue.get("label", f"Cue {i+1}")
                    cue_time = float(cue.get("time", 0)) * 1000  # Convert to milliseconds
                    
                    ET.SubElement(cue_list, "CUE", {
                        "NAME": cue_label,
                        "TYPE": "0",  # 0 = cue point
                        "START": str(cue_time),
                        "LEN": "0.0"
                    })
        
        # Create a separate playlist
        playlists = ET.SubElement(root, "PLAYLISTS")
        node = ET.SubElement(playlists, "NODE", {
            "NAME": "ROOT",
            "TYPE": "FOLDER"
        })
        
        playlist = ET.SubElement(node, "PLAYLIST", {
            "NAME": "CuePilot.AI Mix",
            "TYPE": "LIST",
            "UUID": datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        })
        
        # Playlist entries
        entry_list = ET.SubElement(playlist, "ENTRY")
        
        # Write the XML to file
        tree = ET.ElementTree(root)
        with open(output_path, 'wb') as f:
            f.write(b'<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n')
            tree.write(f, encoding='utf-8')
        
        print(f"[✓] Exported Traktor NML: {output_path}")
        return True
        
    except Exception as e:
        print(f"[!] Error exporting Traktor NML: {e}")
        return False

# Function to export tracks to CSV format
def export_csv(tracks, output_path="CuePilot_AI_Export.csv"):
    """
    Export track list with cues to CSV format
    
    Args:
        tracks: List of track objects
        output_path: Path to save the CSV file
        
    Returns:
        bool: True if successful
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            # Write header
            f.write("Track,Artist,Path,CueLabel,CueTime,Color\n")
            
            # Write each track and its cues
            for track in tracks:
                track_name = track.get("track", "Unknown")
                artist = track.get("artist", "Unknown")
                file_path = track.get("file_path", "")
                
                if "cue_points" in track and track["cue_points"]:
                    for cue in track["cue_points"]:
                        cue_label = cue.get("label", "Cue")
                        cue_time = cue.get("time", 0)
                        cue_color = cue.get("color", 0)
                        
                        f.write(f'"{track_name}","{artist}","{file_path}","{cue_label}",{cue_time},{cue_color}\n')
                else:
                    f.write(f'"{track_name}","{artist}","{file_path}","","",""\n')
        
        print(f"[✓] Exported CSV: {output_path}")
        return True
        
    except Exception as e:
        print(f"[!] Error exporting CSV: {e}")
        return False

# Function to export tracks to all supported formats
def export_all_formats(tracks, base_path=EXPORT_DIR):
    """
    Export tracks to all supported formats
    
    Args:
        tracks: List of track objects
        base_path: Base directory to save exported files
        
    Returns:
        bool: True if successful
    """
    # Ensure the base directory exists
    os.makedirs(base_path, exist_ok=True)
    
    # Export to Rekordbox XML format
    export_to_rekordbox_xml(tracks, os.path.join(base_path, "rekordbox.xml"))
    
    # Export to VirtualDJ playlist format
    export_virtualdj_playlist(tracks, os.path.join(base_path, "virtualdj.xml"))
    
    # Export to Traktor NML format
    export_traktor_nml(tracks, os.path.join(base_path, "traktor.nml"))
    
    # Export to CSV format
    export_csv(tracks, os.path.join(base_path, "cuepoints.csv"))
    
    # Export to Serato crate format
    serato_path = os.path.join(base_path, "_Serato_", "Subcrates")
    export_serato_crate(tracks, serato_path)
    
    return True

# For testing
if __name__ == "__main__":
    # Sample track data
    sample_tracks = [
        {
            "track": "Sample Track 1",
            "artist": "Artist 1",
            "file_path": "music/sample1.mp3",
            "cue_points": [
                {"label": "DROP", "time": 30.0, "color": 1},
                {"label": "8_BEATS_BACK", "time": 27.0, "color": 2},
                {"label": "16_BEATS_BACK", "time": 24.0, "color": 3}
            ]
        },
        {
            "track": "Sample Track 2",
            "artist": "Artist 2",
            "file_path": "music/sample2.mp3",
            "cue_points": [
                {"label": "DROP", "time": 45.0, "color": 1},
                {"label": "CHORUS", "time": 60.0, "color": 4}
            ]
        }
    ]
    
    # Try to load from a sample JSON if it exists
    if os.path.exists(CUE_MAP_JSON):
        try:
            with open(CUE_MAP_JSON, "r") as f:
                sample_tracks = json.load(f)
        except:
            pass
    
    # Export to all formats
    export_all_formats(sample_tracks)