#!/usr/bin/env python3
"""
CuePilot.AI - Cue Injector GUI
Drag-and-drop interface for injecting cue points into Serato .storage files
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""

# Import necessary modules
import os  # Provides functions for interacting with the operating system
import tkinter as tk  # GUI library for creating graphical interfaces
from tkinter import ttk, filedialog, messagebox  # Additional tkinter widgets and dialogs
import json  # Module for working with JSON data

from config import CUE_MAP_JSON

# Import custom modules for cue injection and file matching
try:
    from serato_storage_editor import inject_cues_into_storage  # Function to inject cues into storage files
    from sha1_matcher import build_sha1_map, get_all_storage_files  # Functions for SHA1 mapping and file retrieval
except ImportError:
    print("Error importing CuePilot modules.")  # Print error if custom modules are not found

# Function to load cue points from a JSON file
def load_cue_map(path=CUE_MAP_JSON):
    """Load cue points from JSON file"""
    try:
        with open(path, "r") as f:  # Open the JSON file in read mode
            return json.load(f)  # Parse and return the JSON data
    except Exception as e:
        print(f"[!] Failed to load cue map: {e}")  # Print error if loading fails
        return []  # Return an empty list if loading fails

# Function to match a storage file to its corresponding cue points
def match_track_to_storage(storage_path, cue_map):
    """Match a storage file to its corresponding cue points"""
    filename = os.path.basename(storage_path).replace(".storage", "")  # Extract filename without extension
    for track in cue_map:  # Iterate through the cue map
        if track.get("track_id", "") == filename or track.get("sha1", "") == filename:  # Match by track ID or SHA1
            return track["cue_points"]  # Return the cue points if a match is found
    return None  # Return None if no match is found

# Function to process a folder and inject cue points into storage files
def process_folder(folder_path, cue_map, log_area, preview_list):
    """Process a folder, injecting cue points into storage files"""
    preview_list.delete(0, tk.END)  # Clear the preview list

    sha1_map = build_sha1_map(cue_map)  # Build a SHA1 map for matching

    storage_files = get_all_storage_files(folder_path)  # Retrieve all storage files in the folder
    success_count = 0  # Initialize success counter

    for file in storage_files:  # Iterate through storage files
        filename = os.path.basename(file).replace(".storage", "")  # Extract filename without extension
        if filename in sha1_map:  # Check if the file matches the SHA1 map
            cue_points = sha1_map[filename]  # Get the cue points for the file
            preview_list.insert(tk.END, f"{filename} — {len(cue_points)} cues")  # Add file to preview list
            for cue in cue_points:  # Add individual cue points to preview
                preview_list.insert(tk.END, f"    • {cue['label']} @ {cue['time']}s")
            if inject_cues_into_storage(file, cue_points):  # Inject cues into the storage file
                log_area.insert(tk.END, f"[✓] Injected into {os.path.basename(file)}\n")  # Log success
                success_count += 1  # Increment success counter
            else:
                log_area.insert(tk.END, f"[x] Failed on {os.path.basename(file)}\n")  # Log failure
        else:
            log_area.insert(tk.END, f"[–] No match for {os.path.basename(file)}\n")  # Log no match

    log_area.insert(tk.END, f"\nTotal successful injections: {success_count}\n")  # Log total successes
    log_area.see(tk.END)  # Scroll log area to the end

    return success_count  # Return the success count

# Function to launch the cue injector GUI
def launch_cue_injector():
    """Launch the cue injector GUI"""
    win = tk.Toplevel()  # Create a new top-level window
    win.title("CuePilot.AI — Cue Injector")  # Set the window title
    win.geometry("800x600")  # Set the window size
    win.configure(bg="#222222")  # Set the background color

    # Create a header frame
    header_frame = tk.Frame(win, bg="#111111", height=60)  # Header frame with dark background
    header_frame.pack(fill="x")  # Fill horizontally

    header_label = tk.Label(header_frame, text="Cue Injector", 
                        font=("Arial", 16, "bold"), bg="#111111", fg="#ffffff")  # Header label
    header_label.pack(side="left", padx=20, pady=15)  # Position the label

    # Create the main content frame
    content_frame = tk.Frame(win, bg="#222222")  # Main content frame with dark background
    content_frame.pack(fill="both", expand=True, padx=20, pady=20)  # Fill and expand

    # Instructions label
    instructions = tk.Label(content_frame, text="Drop your Serato Crate or .storage folder below:", 
                        font=("Segoe UI", 12), bg="#222222", fg="#ffffff")  # Instructions text
    instructions.pack(pady=10)  # Add padding

    # Drop zone frame
    drop_frame = tk.Frame(content_frame, bg="#333333", width=600, height=100, bd=2, relief="groove")  # Drop zone
    drop_frame.pack(fill="x", pady=10)  # Fill horizontally
    drop_frame.pack_propagate(False)  # Prevent resizing

    drop_text = tk.Label(drop_frame, text="Drag & drop your _Serato_ or .storage folder here",
                      font=("Segoe UI", 12), bg="#333333", fg="#aaaaaa")  # Drop zone text
    drop_text.pack(expand=True)  # Center the text

    # Browse button
    browse_btn = tk.Button(content_frame, text="Browse for folder", bg="#4CAF50", fg="#ffffff",
                        command=lambda: browse_folder(log_area, preview_list))  # Button to browse for folder
    browse_btn.pack(pady=10)  # Add padding

    # Preview frame
    preview_frame = tk.Frame(content_frame, bg="#222222")  # Frame for preview list
    preview_frame.pack(fill="x", pady=(5, 0))  # Fill horizontally

    preview_label = tk.Label(preview_frame, text="🔍 Cue Preview:", font=("Segoe UI", 10, "bold"),
                         bg="#222222", fg="#ffffff")  # Label for preview section
    preview_label.pack(anchor="w")  # Align to the left

    preview_list = tk.Listbox(content_frame, bg="#2a2a2a", fg="#ffffff", height=10, 
                           font=("Consolas", 10))  # Listbox for previewing cues
    preview_list.pack(fill="x", pady=5)  # Fill horizontally

    # Log area
    log_label = tk.Label(content_frame, text="📋 Processing Log:", font=("Segoe UI", 10, "bold"),
                      bg="#222222", fg="#ffffff")  # Label for log section
    log_label.pack(anchor="w", pady=(10, 0))  # Align to the left

    log_area = tk.Text(content_frame, bg="#2a2a2a", fg="#ffffff", height=10, 
                     font=("Consolas", 10))  # Text area for logs
    log_area.pack(fill="both", expand=True, pady=5)  # Fill and expand

    # Button frame
    button_frame = tk.Frame(content_frame, bg="#222222")  # Frame for buttons
    button_frame.pack(fill="x", pady=10)  # Fill horizontally

    # Export button
    export_button = tk.Button(button_frame, text="Export to Rekordbox XML", 
                           bg="#4CAF50", fg="#ffffff",
                           command=lambda: export_to_rekordbox(log_area))  # Button to export to Rekordbox
    export_button.pack(side="left", padx=5)  # Position to the left

    # Process button
    process_button = tk.Button(button_frame, text="Confirm & Inject Cues", 
                           bg="#ff9800", fg="#ffffff",
                           command=lambda: confirm_injection(log_area, preview_list))  # Button to confirm injection
    process_button.pack(side="right", padx=5)  # Position to the right

    # Setup drag & drop functionality
    def on_drop(event):
        # Get the dropped path
        data = event.data  # Retrieve the dropped data
        if os.path.isfile(data):  # Check if the data is a file
            data = os.path.dirname(data)  # Get the directory of the file

        if os.path.isdir(data):  # Check if the data is a directory
            drop_text.config(text=f"Selected: {data}")  # Update the drop zone text
            log_area.insert(tk.END, f"Scanning folder: {data}\n")  # Log the folder scan

            cue_map = load_cue_map()  # Load the cue map
            if cue_map:  # Check if the cue map is loaded
                process_folder(data, cue_map, log_area, preview_list)  # Process the folder
            else:
                log_area.insert(tk.END, "[!] No cue map loaded.\n")  # Log error if cue map is not loaded
        else:
            log_area.insert(tk.END, "[!] Please drop a valid folder.\n")  # Log error if invalid folder is dropped

    # TkDND setup
    try:
        win.drop_target_register("DND_Files")  # Register drag-and-drop target
        win.dnd_bind("<<Drop>>", on_drop)  # Bind drop event
    except:
        drop_text.config(text="Drag & drop not supported. Use Browse instead.")  # Fallback if TkDND is unavailable

    # Function to browse for a folder
    def browse_folder(log_area, preview_list):
        folder = filedialog.askdirectory(title="Select Serato folder")  # Open folder selection dialog
        if folder:  # Check if a folder is selected
            drop_text.config(text=f"Selected: {folder}")  # Update the drop zone text
            log_area.insert(tk.END, f"Scanning folder: {folder}\n")  # Log the folder scan

            cue_map = load_cue_map()  # Load the cue map
            if cue_map:  # Check if the cue map is loaded
                process_folder(folder, cue_map, log_area, preview_list)  # Process the folder
            else:
                log_area.insert(tk.END, "[!] No cue map loaded.\n")  # Log error if cue map is not loaded

    # Function to confirm injection
    def confirm_injection(log_area, preview_list):
        folder = drop_text.cget("text").replace("Selected: ", "")  # Get the selected folder
        if "Selected: " in drop_text.cget("text") and os.path.isdir(folder):  # Check if a valid folder is selected
            if messagebox.askyesno("Confirm Injection", "This will write cue points to your Serato storage files. Continue?"):  # Confirm injection
                cue_map = load_cue_map()  # Load the cue map
                if cue_map:  # Check if the cue map is loaded
                    success_count = process_folder(folder, cue_map, log_area, preview_list)  # Process the folder
                    messagebox.showinfo("Injection Complete", f"Successfully injected cues into {success_count} files.")  # Show success message
                else:
                    log_area.insert(tk.END, "[!] No cue map loaded.\n")  # Log error if cue map is not loaded
        else:
            log_area.insert(tk.END, "[!] Please select a folder first.\n")  # Log error if no folder is selected

    # Function to export to Rekordbox XML
    def export_to_rekordbox(log_area):
        try:
            from quick_mix_exporter import export_to_rekordbox_xml  # Import Rekordbox export function

            cue_map = load_cue_map()  # Load the cue map
            if cue_map:  # Check if the cue map is loaded
                export_path = filedialog.asksaveasfilename(
                    defaultextension=".xml",
                    filetypes=[("Rekordbox XML", "*.xml")],
                    title="Save Rekordbox XML"
                )  # Open save dialog for Rekordbox XML
                if export_path:  # Check if a path is selected
                    export_to_rekordbox_xml(cue_map, export_path)  # Export to Rekordbox XML
                    log_area.insert(tk.END, f"[✓] Exported to Rekordbox XML: {export_path}\n")  # Log success
                    messagebox.showinfo("Export Complete", f"Rekordbox XML saved to:\n{export_path}")  # Show success message
            else:
                log_area.insert(tk.END, "[!] No cue map loaded.\n")  # Log error if cue map is not loaded
        except Exception as e:
            log_area.insert(tk.END, f"[!] Export failed: {e}\n")  # Log error if export fails

    return win  # Return the window object

# Main entry point for testing
if __name__ == "__main__":
    root = tk.Tk()  # Create the root Tkinter window
    root.withdraw()  # Hide the root window
    app = launch_cue_injector()  # Launch the GUI
    root.mainloop()  # Start the Tkinter event loop