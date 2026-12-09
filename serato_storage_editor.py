#!/usr/bin/env python3
"""
CuePilot.AI - Serato Storage Editor
Binary file manipulation for injecting cue points into Serato .storage files
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""

# Import necessary modules
import os  # For file and directory operations
import struct  # For packing and unpacking binary data
import binascii  # For binary-to-ASCII conversions (not used in this snippet)

# Function to inject cue points into a Serato .storage file
def inject_cues_into_storage(storage_path, cue_list):
    """
    Inject cue points into a Serato .storage file
    
    Args:
        storage_path: Path to the Serato .storage file
        cue_list: List of cue points, each with 'label', 'time', and 'color'
        
    Returns:
        bool: True if successful, False otherwise
    """
    if not os.path.exists(storage_path):  # Check if the file exists
        print(f"[!] File not found: {storage_path}")  # Print error if file is missing
        return False  # Return False to indicate failure

    try:
        # Read the entire file into memory
        with open(storage_path, "rb") as f:
            data = bytearray(f.read())  # Read file as a mutable byte array

        # Look for an existing cue section in the file
        cue_index = data.find(b"cue ")  # Find the "cue " marker
        if cue_index == -1:  # If no cue section is found
            # No cue section found, we'll append one
            # First, verify the file's structure to avoid corruption
            if not verify_serato_format(data):  # Check if the file is a valid Serato file
                print(f"[!] File doesn't appear to be a valid Serato storage file: {storage_path}")  # Print error
                return False  # Return False if the file is invalid
            
            # Append the new cue section at the end of the file
            cue_index = len(data)  # Set the cue index to the end of the file
        else:
            # Truncate the file at the cue section to replace it
            data = data[:cue_index]  # Keep only the data before the cue section

        # Build the cue section
        cue_block = b"cue "  # Start the cue section with the "cue " marker
        # Number of cue points
        cue_block += struct.pack(">I", len(cue_list))  # Pack the number of cue points as an unsigned int

        # Add each cue point
        for cue in cue_list:
            position = cue["time"]  # Get the cue time
            name = cue.get("label", "")  # Get the cue label, default to empty string
            color = cue.get("color", 0)  # Get the cue color, default to 0
            
            # Pack: float position, int color
            cue_block += struct.pack(">fI", float(position), int(color))  # Pack position and color
            # Pack: byte length, string name
            cue_block += struct.pack(">B", len(name))  # Pack the length of the name
            cue_block += name.encode("utf-8")  # Pack the name as a UTF-8 encoded string

        # Combine everything
        data += cue_block  # Append the cue block to the file data

        # Write back to the file
        with open(storage_path, "wb") as f:
            f.write(data)  # Write the modified data back to the file

        print(f"[✓] Injected {len(cue_list)} cues into: {os.path.basename(storage_path)}")  # Print success message
        return True  # Return True to indicate success

    except Exception as e:
        print(f"[ERROR] {e}")  # Print error message
        return False  # Return False to indicate failure

# Function to verify the basic structure of a Serato .storage file
def verify_serato_format(data):
    """
    Basic verification of Serato .storage format to prevent corrupting files
    
    Args:
        data: The binary data to verify
        
    Returns:
        bool: True if it appears to be valid, False otherwise
    """
    # Serato files generally have some identifiable marker
    # This is a simplified check
    if b"Serato" in data or b"vrsn" in data:  # Check for common markers
        return True  # Return True if markers are found
    
    # Additional safeguard: minimum size
    if len(data) < 200:  # Arbitrary minimum size
        return False  # Return False if the file is too small
        
    return True  # Return True if all checks pass

# Function to extract existing cue points from a Serato .storage file
def extract_cues_from_storage(storage_path):
    """
    Extract existing cue points from a Serato .storage file
    
    Args:
        storage_path: Path to the Serato .storage file
        
    Returns:
        list: List of cue points, or None if error
    """
    if not os.path.exists(storage_path):  # Check if the file exists
        print(f"[!] File not found: {storage_path}")  # Print error if file is missing
        return None  # Return None to indicate failure

    try:
        with open(storage_path, "rb") as f:
            data = f.read()  # Read the file data

        # Find cue section
        cue_index = data.find(b"cue ")  # Find the "cue " marker
        if cue_index == -1:  # If no cue section is found
            print(f"[!] No cue section found in {storage_path}")  # Print error message
            return []  # Return an empty list

        # Read number of cue points
        num_cues = struct.unpack(">I", data[cue_index + 4:cue_index + 8])[0]  # Unpack the number of cue points
        
        # Extract cue points
        cues = []  # Initialize an empty list to store cue points
        pos = cue_index + 8  # Start reading after the number of cue points
        
        for i in range(num_cues):
            # Read position and color
            position, color = struct.unpack(">fI", data[pos:pos + 8])  # Unpack position and color
            pos += 8  # Move the pointer forward
            
            # Read name
            name_length = data[pos]  # Get the length of the name
            pos += 1  # Move the pointer forward
            name = data[pos:pos + name_length].decode("utf-8")  # Decode the name
            pos += name_length  # Move the pointer forward
            
            cues.append({
                "time": position,  # Add the cue time
                "color": color,  # Add the cue color
                "label": name  # Add the cue label
            })

        return cues  # Return the list of cue points

    except Exception as e:
        print(f"[ERROR] {e}")  # Print error message
        return None  # Return None to indicate failure

# Main function for testing the script
if __name__ == "__main__":
    # Example usage
    import json  # Import JSON module for handling test data
    
    # Test cue points
    test_cues = [
        {"label": "DROP", "time": 30.0, "color": 1},  # Cue point at 30 seconds
        {"label": "8_BEATS_BACK", "time": 27.0, "color": 2},  # Cue point at 27 seconds
        {"label": "16_BEATS_BACK", "time": 24.0, "color": 3}  # Cue point at 24 seconds
    ]
    
    # Test injection
    storage_file = "_Serato_/.storage/demo.storage"  # Path to the test storage file
    if os.path.exists(storage_file):  # Check if the test file exists
        print(f"Testing injection on {storage_file}")  # Print test message
        result = inject_cues_into_storage(storage_file, test_cues)  # Inject test cue points
        print(f"Injection result: {'Success' if result else 'Failed'}")  # Print result message
        
        # Read back
        print("Reading back cue points:")  # Print message
        cues = extract_cues_from_storage(storage_file)  # Extract cue points
        for cue in cues:  # Iterate through extracted cue points
            print(f"- {cue['label']} @ {cue['time']}s, color: {cue['color']}")  # Print each cue point
    else:
        print(f"Test file not found: {storage_file}")  # Print error message
        print("Create a '_Serato_/.storage' directory with a demo.storage file to test.")  # Print instructions