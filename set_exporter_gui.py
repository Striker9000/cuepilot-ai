#!/usr/bin/env python3
"""
CuePilot.AI - Set Exporter GUI
AI-powered Perfect Set Builder with GUI
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""
import os  # Provides functions for interacting with the operating system
import json  # Allows working with JSON data
import tkinter as tk  # Provides GUI components
from tkinter import ttk, filedialog, messagebox  # Additional GUI components for styling, file dialogs, and message boxes
import threading  # Enables running tasks in the background without freezing the UI
import datetime  # Provides date and time utilities

from config import LIBRARY_JSON

# Optional audio analysis and visualization
try:
    import matplotlib  # Library for creating visualizations
    matplotlib.use('TkAgg')  # Use Tkinter backend for matplotlib
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # Embeds matplotlib figures in Tkinter
    import matplotlib.pyplot as plt  # Provides plotting functions
    import numpy as np  # Library for numerical computations
    HAS_MATPLOTLIB = True  # Flag indicating matplotlib is available
except ImportError:
    HAS_MATPLOTLIB = False  # Flag indicating matplotlib is not available

class SetBuilderApp:
    def __init__(self, master):
        self.master = master  # Reference to the main Tkinter window
        self.master.title("CuePilot.AI - Perfect Set Builder")  # Set the window title
        self.master.geometry("900x700")  # Set the window size
        self.master.configure(bg="#222222")  # Set the background color
        
        # Load data
        self.library_data = []  # Initialize an empty list for library data
        self.history_data = []  # Initialize an empty list for history data
        self.set_tracks = []  # Initialize an empty list for the generated set
        self.energy_curve = "Chill → Hype"  # Default energy curve
        
        self.create_widgets()  # Call method to create GUI components
        
    def create_widgets(self):
        # Header frame
        header_frame = tk.Frame(self.master, bg="#111111", height=60)  # Create a frame for the header
        header_frame.pack(fill="x")  # Make the frame span the entire width of the window
        
        header_label = tk.Label(header_frame, text="Perfect Set Builder", 
                              font=("Arial", 16, "bold"), bg="#111111", fg="#ffffff")  # Create a label for the header
        header_label.pack(side="left", padx=20, pady=15)  # Position the label on the left with padding
        
        # Main content frame - split into left and right panels
        content_frame = tk.Frame(self.master, bg="#222222")  # Create a frame for the main content
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)  # Allow the frame to expand and add padding
        
        # Left panel - controls
        left_panel = tk.Frame(content_frame, bg="#333333", width=250)  # Create a frame for the left panel
        left_panel.pack(side="left", fill="y", padx=(0, 10))  # Position the panel on the left and add padding
        
        # Create control sections in left panel
        self.create_library_section(left_panel)  # Add the library section to the left panel
        self.create_set_params_section(left_panel)  # Add the set parameters section to the left panel
        
        # Right panel - results and visualizations
        right_panel = tk.Frame(content_frame, bg="#333333")  # Create a frame for the right panel
        right_panel.pack(side="right", fill="both", expand=True)  # Position the panel on the right and allow it to expand
        
        # Create result section in right panel
        self.create_result_section(right_panel)  # Add the result section to the right panel
        
        # Status bar at bottom
        status_bar = tk.Frame(self.master, bg="#111111", height=25)  # Create a frame for the status bar
        status_bar.pack(side="bottom", fill="x")  # Position the status bar at the bottom and make it span the width
        
        self.status_var = tk.StringVar(value="Ready")  # Create a StringVar to hold the status text
        status_label = tk.Label(status_bar, textvariable=self.status_var, 
                              font=("Arial", 9), bg="#111111", fg="#4CAF50")  # Create a label to display the status
        status_label.pack(side="left", padx=10, pady=3)  # Position the label on the left with padding
        
    def create_library_section(self, parent):
        """Create the library selection section"""
        section_frame = tk.LabelFrame(parent, text="Library", font=("Arial", 10, "bold"),
                                   bg="#333333", fg="#ffffff", padx=10, pady=10)  # Create a labeled frame for the library section
        section_frame.pack(fill="x", padx=10, pady=10)  # Add padding and make it span the width
        
        # Library folder selection
        browse_btn = tk.Button(section_frame, text="Browse Library", 
                            command=self.browse_library)  # Create a button to browse for the library folder
        browse_btn.pack(fill="x", pady=5)  # Position the button and add padding
        
        # Library info display
        self.library_info_var = tk.StringVar(value="No library loaded")  # Create a StringVar to hold library info text
        library_info = tk.Label(section_frame, textvariable=self.library_info_var,
                             font=("Arial", 9), bg="#333333", fg="#aaaaaa",
                             wraplength=220)  # Create a label to display library info
        library_info.pack(fill="x", pady=5)  # Position the label and add padding
        
        # History folder selection (optional)
        history_frame = tk.Frame(section_frame, bg="#333333")  # Create a frame for history folder selection
        history_frame.pack(fill="x", pady=5)  # Add padding and make it span the width
        
        history_label = tk.Label(history_frame, text="Use Set History:", 
                               bg="#333333", fg="#ffffff")  # Create a label for the history checkbox
        history_label.pack(side="left")  # Position the label on the left
        
        self.use_history_var = tk.BooleanVar(value=False)  # Create a BooleanVar for the history checkbox state
        history_check = tk.Checkbutton(history_frame, variable=self.use_history_var,
                                     bg="#333333", fg="#ffffff", 
                                     selectcolor="#222222")  # Create a checkbox for using set history
        history_check.pack(side="left", padx=5)  # Position the checkbox and add padding
        
        history_btn = tk.Button(section_frame, text="Browse History Folder",
                             command=self.browse_history)  # Create a button to browse for the history folder
        history_btn.pack(fill="x", pady=5)  # Position the button and add padding
        
    def create_set_params_section(self, parent):
        """Create set parameters section"""
        section_frame = tk.LabelFrame(parent, text="Set Parameters", font=("Arial", 10, "bold"),
                                   bg="#333333", fg="#ffffff", padx=10, pady=10)  # Create a labeled frame for set parameters
        section_frame.pack(fill="x", padx=10, pady=10)  # Add padding and make it span the width
        
        # Duration selection
        duration_frame = tk.Frame(section_frame, bg="#333333")  # Create a frame for duration selection
        duration_frame.pack(fill="x", pady=5)  # Add padding and make it span the width
        
        duration_label = tk.Label(duration_frame, text="Duration:", 
                                bg="#333333", fg="#ffffff")  # Create a label for duration
        duration_label.pack(side="left")  # Position the label on the left
        
        self.duration_var = tk.StringVar(value="15")  # Create a StringVar to hold the selected duration
        duration_options = ["7", "15", "30", "60", "90"]  # Define available duration options
        duration_menu = ttk.Combobox(duration_frame, textvariable=self.duration_var,
                                  values=duration_options, width=5)  # Create a dropdown menu for duration selection
        duration_menu.pack(side="left", padx=5)  # Position the dropdown menu and add padding
        
        minutes_label = tk.Label(duration_frame, text="minutes", 
                               bg="#333333", fg="#ffffff")  # Create a label for minutes
        minutes_label.pack(side="left")  # Position the label on the left
        
        # Energy curve selection
        energy_frame = tk.Frame(section_frame, bg="#333333")  # Create a frame for energy curve selection
        energy_frame.pack(fill="x", pady=5)  # Add padding and make it span the width
        
        energy_label = tk.Label(energy_frame, text="Energy Curve:", 
                              bg="#333333", fg="#ffffff")  # Create a label for energy curve
        energy_label.pack(side="left")  # Position the label on the left
        
        self.energy_var = tk.StringVar(value="Chill → Hype")  # Create a StringVar to hold the selected energy curve
        energy_options = ["Chill → Hype", "High Energy", "Bounce", "Custom"]  # Define available energy curve options
        energy_menu = ttk.Combobox(energy_frame, textvariable=self.energy_var,
                               values=energy_options, width=15)  # Create a dropdown menu for energy curve selection
        energy_menu.pack(side="left", padx=5)  # Position the dropdown menu and add padding
        
        # BPM range
        bpm_frame = tk.Frame(section_frame, bg="#333333")  # Create a frame for BPM range selection
        bpm_frame.pack(fill="x", pady=5)  # Add padding and make it span the width
        
        bpm_label = tk.Label(bpm_frame, text="BPM Range:", 
                           bg="#333333", fg="#ffffff")  # Create a label for BPM range
        bpm_label.pack(side="left")  # Position the label on the left
        
        self.min_bpm_var = tk.StringVar(value="90")  # Create a StringVar to hold the minimum BPM
        min_bpm_entry = ttk.Entry(bpm_frame, textvariable=self.min_bpm_var, width=5)  # Create an entry field for minimum BPM
        min_bpm_entry.pack(side="left", padx=5)  # Position the entry field and add padding
        
        bpm_to_label = tk.Label(bpm_frame, text="to", bg="#333333", fg="#ffffff")  # Create a label for "to"
        bpm_to_label.pack(side="left")  # Position the label on the left
        
        self.max_bpm_var = tk.StringVar(value="130")  # Create a StringVar to hold the maximum BPM
        max_bpm_entry = ttk.Entry(bpm_frame, textvariable=self.max_bpm_var, width=5)  # Create an entry field for maximum BPM
        max_bpm_entry.pack(side="left", padx=5)  # Position the entry field and add padding
        
        # Genre filter
        genre_frame = tk.Frame(section_frame, bg="#333333")  # Create a frame for genre filter
        genre_frame.pack(fill="x", pady=5)  # Add padding and make it span the width
        
        genre_label = tk.Label(genre_frame, text="Genre Filter:", 
                            bg="#333333", fg="#ffffff")  # Create a label for genre filter
        genre_label.pack(side="left")  # Position the label on the left
        
        self.genre_var = tk.StringVar(value="Any")  # Create a StringVar to hold the selected genre
        genre_entry = ttk.Entry(genre_frame, textvariable=self.genre_var, width=15)  # Create an entry field for genre filter
        genre_entry.pack(side="left", padx=5)  # Position the entry field and add padding
        
        # Generate button
        generate_btn = tk.Button(section_frame, text="🧠 Generate Perfect Set", 
                              bg="#4CAF50", fg="#ffffff", command=self.generate_set)  # Create a button to generate the set
        generate_btn.pack(fill="x", pady=10)  # Position the button and add padding
        
        # Export buttons
        export_frame = tk.Frame(section_frame, bg="#333333")  # Create a frame for export buttons
        export_frame.pack(fill="x", pady=5)  # Add padding and make it span the width
        
        export_text_btn = tk.Button(export_frame, text="Export as Text",  # Create a button to export the set as a text file
                                command=self.export_as_text)  # Link the button to the export_as_text method
        export_text_btn.pack(side="left", fill="x", expand=True, padx=(0, 2))  # Position the button on the left with padding
        
        export_xml_btn = tk.Button(export_frame, text="Export for Rekordbox",  # Create a button to export the set as Rekordbox XML
                               command=self.export_as_rekordbox)  # Link the button to the export_as_rekordbox method
        export_xml_btn.pack(side="right", fill="x", expand=True, padx=(2, 0))  # Position the button on the right with padding
        
    def create_result_section(self, parent):
        """Create the results section for displaying the generated set"""
        # Notebook with tabs
        notebook = ttk.Notebook(parent)  # Create a notebook widget to hold tabs
        notebook.pack(fill="both", expand=True, padx=10, pady=10)  # Allow the notebook to expand and add padding
        
        # Set list tab
        set_tab = ttk.Frame(notebook)  # Create a frame for the "Set List" tab
        notebook.add(set_tab, text="Set List")  # Add the tab to the notebook with the label "Set List"
        
        # Set list display - with columns
        columns = ("Position", "Track", "Artist", "BPM", "Duration", "Energy")  # Define the columns for the set list
        self.set_tree = ttk.Treeview(set_tab, columns=columns, show="headings")  # Create a Treeview widget to display the set list
        
        # Define headings and columns
        for col in columns:  # Iterate over the column names
            self.set_tree.heading(col, text=col)  # Set the heading text for each column
        
        self.set_tree.column("Position", width=60, anchor="center")  # Set the width and alignment for the "Position" column
        self.set_tree.column("Track", width=200)  # Set the width for the "Track" column
        self.set_tree.column("Artist", width=150)  # Set the width for the "Artist" column
        self.set_tree.column("BPM", width=60, anchor="center")  # Set the width and alignment for the "BPM" column
        self.set_tree.column("Duration", width=70, anchor="center")  # Set the width and alignment for the "Duration" column
        self.set_tree.column("Energy", width=70, anchor="center")  # Set the width and alignment for the "Energy" column
        
        self.set_tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)  # Position the Treeview widget and allow it to expand
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(set_tab, orient="vertical",  # Create a vertical scrollbar for the Treeview
                                command=self.set_tree.yview)  # Link the scrollbar to the Treeview's vertical scrolling
        tree_scroll.pack(side="right", fill="y")  # Position the scrollbar on the right and make it fill vertically
        self.set_tree.configure(yscrollcommand=tree_scroll.set)  # Configure the Treeview to use the scrollbar
        
        # Context menu for set list
        self.tree_context_menu = tk.Menu(self.set_tree, tearoff=0)  # Create a context menu for the Treeview
        self.tree_context_menu.add_command(label="Move Up",  # Add a "Move Up" option to the context menu
                                         command=lambda: self.move_track(-1))  # Link it to the move_track method with direction -1
        self.tree_context_menu.add_command(label="Move Down",  # Add a "Move Down" option to the context menu
                                         command=lambda: self.move_track(1))  # Link it to the move_track method with direction 1
        self.tree_context_menu.add_separator()  # Add a separator line to the context menu
        self.tree_context_menu.add_command(label="Remove Track",  # Add a "Remove Track" option to the context menu
                                         command=self.remove_track)  # Link it to the remove_track method
        
        self.set_tree.bind("<Button-3>", self.show_context_menu)  # Bind right-click to show the context menu
        
        # Energy visualization tab
        if HAS_MATPLOTLIB:  # Check if matplotlib is available
            visual_tab = ttk.Frame(notebook)  # Create a frame for the "Energy Curve" tab
            notebook.add(visual_tab, text="Energy Curve")  # Add the tab to the notebook with the label "Energy Curve"
            self.create_visualization(visual_tab)  # Call the method to create the energy curve visualization
        
    def create_visualization(self, parent):
        """Create energy curve visualization using matplotlib"""
        # Create a figure
        self.fig, self.ax = plt.subplots(figsize=(7, 4))  # Create a matplotlib figure and axes
        self.fig.patch.set_facecolor('#333333')  # Set the background color of the figure
        
        # Create the canvas
        self.canvas = FigureCanvasTkAgg(self.fig, parent)  # Create a canvas to embed the figure in Tkinter
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)  # Position the canvas and allow it to expand
        
        # Initial empty plot
        self.ax.set_facecolor('#444444')  # Set the background color of the axes
        self.ax.set_title("Energy Curve", color='white')  # Set the title of the plot
        self.ax.set_xlabel("Time (minutes)", color='white')  # Set the x-axis label
        self.ax.set_ylabel("Energy Level", color='white')  # Set the y-axis label
        self.ax.tick_params(colors='white')  # Set the color of the tick labels
        self.ax.spines['bottom'].set_color('white')  # Set the color of the bottom spine
        self.ax.spines['top'].set_color('white')  # Set the color of the top spine
        self.ax.spines['right'].set_color('white')  # Set the color of the right spine
        self.ax.spines['left'].set_color('white')  # Set the color of the left spine
        
        # Will update this after set generation
        self.ax.plot([0], [0], '-o', color='#4CAF50')  # Plot an initial empty line
        
        self.canvas.draw()  # Draw the canvas
        
    def update_visualization(self):
        """Update the energy curve visualization with current set data"""
        if not HAS_MATPLOTLIB or not self.set_tracks:  # Check if matplotlib is available and there are tracks in the set
            return  # Exit the function if conditions are not met
            
        # Clear the plot
        self.ax.clear()  # Clear the axes
        
        # Set styling
        self.ax.set_facecolor('#444444')  # Set the background color of the axes
        self.ax.set_title("Perfect Set Energy Curve", color='white')  # Set the title of the plot
        self.ax.set_xlabel("Time (minutes)", color='white')  # Set the x-axis label
        self.ax.set_ylabel("Energy Level", color='white')  # Set the y-axis label
        self.ax.tick_params(colors='white')  # Set the color of the tick labels
        self.ax.spines['bottom'].set_color('white')  # Set the color of the bottom spine
        self.ax.spines['top'].set_color('white')  # Set the color of the top spine
        self.ax.spines['right'].set_color('white')  # Set the color of the right spine
        self.ax.spines['left'].set_color('white')  # Set the color of the left spine
        
        # Extract time and energy data
        times = [0]  # Start at 0
        energies = [0.2 if self.energy_curve == "Chill → Hype" else 0.6]  # Start energy
        
        current_time = 0  # Initialize the current time
        for track in self.set_tracks:  # Iterate over the tracks in the set
            current_time += track.get("duration", 3) / 60  # Convert duration to minutes and add to current time
            times.append(current_time)  # Append the current time to the times list
            energies.append(track.get("energy_score", 0.5))  # Append the energy score to the energies list
        
        # Plot the data with gradient color based on energy
        for i in range(1, len(times)):  # Iterate over the times list
            self.ax.plot([times[i-1], times[i]],  # Plot a line segment between consecutive times
                      [energies[i-1], energies[i]],  # Plot a line segment between consecutive energies
                      '-o',  # Use line with markers
                      color=self.get_energy_color(energies[i]),  # Get the color based on energy level
                      linewidth=2,  # Set the line width
                      markersize=5)  # Set the marker size
            
        # Set the y-axis range
        self.ax.set_ylim([0, 1])  # Set the y-axis limits
        
        # Show grid
        self.ax.grid(True, linestyle='--', alpha=0.3)  # Enable grid with dashed lines and transparency
        
        # Refresh the canvas
        self.canvas.draw()  # Redraw the canvas
        
    def get_energy_color(self, energy_value):
        """Get a color based on energy level"""
        if energy_value < 0.3:  # Check if energy level is low
            return '#2196F3'  # Blue for low energy
        elif energy_value < 0.6:  # Check if energy level is medium
            return '#FFEB3B'  # Yellow for medium energy
        else:  # Energy level is high
            return '#FF5722'  # Orange/red for high energy
            
    def browse_library(self):
        """Browse for library folder"""
        folder = filedialog.askdirectory(title="Select Music Library")  # Open a dialog to select a folder
        if folder:  # Check if a folder was selected
            self.status_var.set("Loading library...")  # Update the status
            self.master.update_idletasks()  # Refresh the UI
            
            # Run in a thread to avoid freezing UI
            thread = threading.Thread(target=self.load_library, args=(folder,))  # Create a thread to load the library
            thread.daemon = True  # Set the thread as a daemon
            thread.start()  # Start the thread
            
    def load_library(self, folder):
        """Load library in background thread"""
        try:
            # Try to load from library_data.json in the folder first
            json_path = os.path.join(folder, LIBRARY_JSON)  # Construct the path to the JSON file
            
            if os.path.exists(json_path):  # Check if the JSON file exists
                with open(json_path, 'r') as f:  # Open the JSON file in read mode
                    self.library_data = json.load(f)  # Load the data from the JSON file
            else:
                # Otherwise scan the library directly
                # This would normally use library_scanner.py
                # For demo purposes, let's simulate a library
                from library_scanner import scan_folder, export_to_json  # Import the library scanner functions
                self.library_data = scan_folder(folder, skip_audio_analysis=False)  # Scan the folder for tracks
                export_to_json(self.library_data, LIBRARY_JSON)  # Export the scanned data to a JSON file
            
            # Update UI
            self.master.after(0, self.update_library_info)  # Schedule the update_library_info method to run in the main thread
            
        except Exception as e:  # Handle any exceptions
            self.master.after(0, lambda: self.status_var.set(f"Error loading library: {e}"))  # Update the status with the error message
            
    def update_library_info(self):
        """Update library info display"""
        if self.library_data:  # Check if library data is available
            num_tracks = len(self.library_data)  # Get the number of tracks in the library
            info_text = f"Loaded {num_tracks} tracks"  # Create the info text
            
            # Get BPM range and genres
            bpms = [track.get("bpm", 0) for track in self.library_data if "bpm" in track]  # Extract BPM values from the tracks
            if bpms:  # Check if BPM values are available
                min_bpm = min(bpms)  # Get the minimum BPM
                max_bpm = max(bpms)  # Get the maximum BPM
                info_text += f"\nBPM Range: {min_bpm:.0f}-{max_bpm:.0f}"  # Add the BPM range to the info text
                
                # Update BPM range entries
                self.min_bpm_var.set(f"{min_bpm:.0f}")  # Update the minimum BPM entry
                self.max_bpm_var.set(f"{max_bpm:.0f}")  # Update the maximum BPM entry
                
            # Get unique genres
            genres = set()  # Initialize an empty set to hold unique genres
            for track in self.library_data:  # Iterate over the tracks in the library
                if "genre" in track and track["genre"] != "Unknown":  # Check if the track has a valid genre
                    genres.add(track["genre"])  # Add the genre to the set
            
            if genres:  # Check if genres are available
                info_text += f"\nGenres: {len(genres)}"  # Add the number of genres to the info text
            
            self.library_info_var.set(info_text)  # Update the library info variable
            self.status_var.set(f"Loaded {num_tracks} tracks")  # Update the status
        else:  # No library data available
            self.library_info_var.set("No library loaded")  # Update the library info variable
            self.status_var.set("Ready")  # Update the status
            
    def browse_history(self):
        """Browse for DJ history folder"""
        folder = filedialog.askdirectory(title="Select Serato History Folder")  # Open a dialog to select a folder
        if folder:  # Check if a folder was selected
            self.status_var.set("Loading set history...")  # Update the status
            self.master.update_idletasks()  # Refresh the UI
            
            # Run in a thread to avoid freezing UI
            thread = threading.Thread(target=self.load_history, args=(folder,))  # Create a thread to load the history
            thread.daemon = True  # Set the thread as a daemon
            thread.start()  # Start the thread
    
    def load_history(self, folder):
        """Load history files in background thread"""
        try:
            # This would parse Serato or Rekordbox history files
            # For demo purposes, just simulate history data
            self.history_data = []  # Initialize an empty list to hold history data
            history_files = [f for f in os.listdir(folder) if f.endswith('.txt') or f.endswith('.session')]  # Get the history files
            
            for file in history_files[:10]:  # Limit for demo
                # Process each history file
                self.history_data.append({  # Add a simulated history session
                    "date": datetime.datetime.now().strftime("%Y-%m-%d"),  # Add the current date
                    "tracks": []  # Add an empty list of tracks
                })
            
            # Update UI
            self.master.after(0, lambda: self.status_var.set(f"Loaded {len(self.history_data)} history sessions"))  # Update the status
            
        except Exception as e:  # Handle any exceptions
            self.master.after(0, lambda: self.status_var.set(f"Error loading history: {e}"))  # Update the status with the error message
    
    def generate_set(self):
        """Generate a perfect set based on parameters"""
        if not self.library_data:  # Check if library data is available
            messagebox.showerror("Error", "Please load a library first.")  # Show an error message
            return  # Exit the function
        
        # Get parameters
        try:
            duration_min = int(self.duration_var.get())  # Get the duration in minutes
            min_bpm = int(self.min_bpm_var.get())  # Get the minimum BPM
            max_bpm = int(self.max_bpm_var.get())  # Get the maximum BPM
            genre_filter = self.genre_var.get()  # Get the genre filter
            self.energy_curve = self.energy_var.get()  # Get the energy curve
            use_history = self.use_history_var.get()  # Get the use history flag
        except ValueError:  # Handle invalid parameter values
            messagebox.showerror("Error", "Invalid parameters. Please check your inputs.")  # Show an error message
            return  # Exit the function
            
        # Clear existing set
        for item in self.set_tree.get_children():  # Iterate over the items in the set tree
            self.set_tree.delete(item)  # Delete each item
            
        self.status_var.set("Generating perfect set...")  # Update the status
        self.master.update_idletasks()  # Refresh the UI
        
        # Run generation in a thread to avoid freezing UI
        thread = threading.Thread(
            target=self.build_set_thread,  # Set the target method to build_set_thread
            args=(duration_min, min_bpm, max_bpm, genre_filter, use_history)  # Pass the parameters to the method
        )
        thread.daemon = True  # Set the thread as a daemon
        thread.start()  # Start the thread
        
    def build_set_thread(self, duration_min, min_bpm, max_bpm, genre_filter, use_history):
        """Build the set in a background thread"""
        try:
            # Apply filters
            filtered_tracks = self.filter_library(min_bpm, max_bpm, genre_filter)  # Filter the library based on the criteria
            
            if not filtered_tracks:  # Check if there are any filtered tracks
                self.master.after(0, lambda: messagebox.showinfo("No Tracks", 
                                                          "No tracks match your criteria."))  # Show an info message
                return  # Exit the function
            
            # Sort and score tracks based on energy curve
            if self.energy_curve == "Chill → Hype":  # Check if the energy curve is "Chill → Hype"
                filtered_tracks.sort(key=lambda t: t.get("energy_score", 0))  # Sort the tracks by energy score in ascending order
            elif self.energy_curve == "High Energy":  # Check if the energy curve is "High Energy"
                filtered_tracks.sort(key=lambda t: t.get("energy_score", 0), reverse=True)  # Sort the tracks by energy score in descending order
            else:  # For "Bounce" or "Custom"
                import random  # Import the random module
                random.shuffle(filtered_tracks)  # Shuffle the tracks randomly
                
            # Select tracks to fit duration
            self.set_tracks = []  # Initialize an empty list to hold the selected tracks
            total_duration = 0  # Initialize the total duration
            target_duration_sec = duration_min * 60  # Convert the target duration to seconds
            
            # Apply transition logic
            for track in filtered_tracks:  # Iterate over the filtered tracks
                if total_duration >= target_duration_sec:  # Check if the total duration exceeds the target duration
                    break  # Exit the loop
                    
                track_duration = track.get("duration", 180)  # Get the track duration or default to 3 minutes
                
                # Add the track if it fits
                if total_duration + track_duration <= target_duration_sec * 1.05:  # Check if the track fits within the target duration
                    self.set_tracks.append(track)  # Add the track to the set
                    total_duration += track_duration  # Update the total duration
            
            # Update the UI in the main thread
            self.master.after(0, self.update_set_display)  # Schedule the update_set_display method to run in the main thread
            
        except Exception as e:  # Handle any exceptions
            import traceback  # Import the traceback module
            traceback.print_exc()  # Print the traceback
            self.master.after(0, lambda: self.status_var.set(f"Error generating set: {e}"))  # Update the status with the error message
            
    def filter_library(self, min_bpm, max_bpm, genre_filter):
        """Filter library based on criteria"""
        filtered = []  # Initialize an empty list to hold the filtered tracks
        
        for track in self.library_data:  # Iterate over the tracks in the library
            # BPM filter
            bpm = track.get("bpm", 0)  # Get the BPM or default to 0
            if bpm < min_bpm or bpm > max_bpm:  # Check if the BPM is outside the range
                continue  # Skip the track
                
            # Genre filter
            if genre_filter != "Any" and genre_filter.lower() not in str(track.get("genre", "")).lower():  # Check if the genre does not match
                continue  # Skip the track
                
            # Duration filter - exclude very short or very long tracks
            duration = track.get("duration", 0)  # Get the duration or default to 0
            if duration < 60 or duration > 600:  # Check if the duration is outside the range
                continue  # Skip the track
                
            filtered.append(track)  # Add the track to the filtered list
            
        return filtered  # Return the filtered list
        
    def update_set_display(self):
        """Update the set display with selected tracks"""
        # Clear display
        for item in self.set_tree.get_children():  # Iterate over the items in the set tree
            self.set_tree.delete(item)  # Delete each item
            
        # Add tracks to the display
        position = 1  # Initialize the position counter
        for track in self.set_tracks:  # Iterate over the tracks in the set
            # Get track data
            title = track.get("title", track.get("track", "Unknown"))  # Get the track title or fallback to "Unknown"
            artist = track.get("artist", "Unknown")  # Get the artist name or fallback to "Unknown"
            bpm = track.get("bpm", 0)  # Get the BPM or fallback to 0
            duration = track.get("duration", 0)  # Get the duration or fallback to 0
            energy = track.get("energy_score", 0)  # Get the energy score or fallback to 0
            
            # Format for display
            duration_str = f"{int(duration // 60)}:{int(duration % 60):02d}"  # Format the duration as MM:SS
            energy_percent = f"{energy:.2f}" if isinstance(energy, float) else "N/A"  # Format the energy score as a percentage
            
            self.set_tree.insert("", "end", values=(  # Insert the track data into the set tree
                position,  # Position in the set
                title,  # Track title
                artist,  # Artist name
                f"{bpm:.1f}" if isinstance(bpm, (int, float)) else "?",  # BPM value
                duration_str,  # Duration string
                energy_percent  # Energy score
            ))
            
            position += 1  # Increment the position counter
            
        # Update the visualization
        if HAS_MATPLOTLIB:  # Check if matplotlib is available
            self.update_visualization()  # Call the update_visualization method
            
        # Update status
        self.status_var.set(f"Perfect Set: {len(self.set_tracks)} tracks, {sum(t.get('duration', 0) for t in self.set_tracks) / 60:.1f} minutes total")  # Update the status
        
    def show_context_menu(self, event):
        """Show context menu on right-click"""
        if self.set_tracks:  # Check if there are tracks in the set
            # Get selected item
            item = self.set_tree.identify("item", event.x, event.y)  # Identify the item under the cursor
            if item:  # Check if an item was identified
                # Select the item first
                self.set_tree.selection_set(item)  # Set the selection to the identified item
                # Show the menu
                self.tree_context_menu.post(event.x_root, event.y_root)  # Post the context menu at the cursor position
                
    def move_track(self, direction):
        """Move a track up or down in the set"""
        selected = self.set_tree.selection()  # Get the selected items in the set tree
        if not selected:  # Check if no items are selected
            return  # Exit the function
            
        # Get current index
        selected_id = selected[0]  # Get the ID of the first selected item
        current_index = self.set_tree.index(selected_id)  # Get the index of the selected item
        
        # Calculate new index
        new_index = current_index + direction  # Calculate the new index based on the direction
        
        # Make sure the new index is valid
        if 0 <= new_index < len(self.set_tracks):  # Check if the new index is within the valid range
            # Swap in the data model
            self.set_tracks[current_index], self.set_tracks[new_index] = (  # Swap the tracks in the set
                self.set_tracks[new_index], self.set_tracks[current_index]
            )
            
            # Update the display
            self.update_set_display()  # Call the update_set_display method
            
            # Re-select the moved item
            new_item = self.set_tree.get_children()[new_index]  # Get the new item at the new index
            self.set_tree.selection_set(new_item)  # Set the selection to the new item
            self.set_tree.see(new_item)  # Scroll to the new item
            
    def remove_track(self):
        """Remove a track from the set"""
        selected = self.set_tree.selection()  # Get the selected items in the set tree
        if not selected:  # Check if no items are selected
            return  # Exit the function
            
        # Get current index
        selected_id = selected[0]  # Get the ID of the first selected item
        current_index = self.set_tree.index(selected_id)  # Get the index of the selected item
        
        # Remove from data model
        if 0 <= current_index < len(self.set_tracks):  # Check if the index is within the valid range
            del self.set_tracks[current_index]  # Delete the track from the set
            
            # Update the display
            self.update_set_display()  # Call the update_set_display method
            
    def export_as_text(self):
        """Export the set as a text file"""
        if not self.set_tracks:  # Check if there are tracks in the set
            messagebox.showinfo("No Set", "No set to export.")  # Show a message if the set is empty
            return  # Exit the function if no set is available to export
            
        file_path = filedialog.asksaveasfilename(  # Open a save dialog to get the file path for saving the text file
            defaultextension=".txt",  # Default file extension is .txt
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],  # Allow saving as text or any file type
            title="Save Perfect Set"  # Title of the save dialog
        )
        
        if not file_path:  # If no file path is selected, exit the function
            return
            
        try:
            with open(file_path, 'w') as f:  # Open the selected file in write mode
                f.write(f"CuePilot.AI - Perfect Set Builder\n")  # Write the header
                f.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n")  # Write the generation timestamp
                f.write(f"Duration: {self.duration_var.get()} minutes\n")  # Write the set duration
                f.write(f"Energy Curve: {self.energy_var.get()}\n\n")  # Write the energy curve
                
                position = 1  # Initialize the track position counter
                for track in self.set_tracks:  # Iterate over the tracks in the set
                    title = track.get("title", track.get("track", "Unknown"))  # Get the track title or fallback to "Unknown"
                    artist = track.get("artist", "Unknown")  # Get the artist name or fallback to "Unknown"
                    bpm = track.get("bpm", 0)  # Get the BPM or fallback to 0
                    duration = track.get("duration", 0)  # Get the duration or fallback to 0
                    
                    duration_str = f"{int(duration // 60)}:{int(duration % 60):02d}"  # Format the duration as MM:SS
                    f.write(f"{position}. {artist} - {title} ({bpm:.1f} BPM, {duration_str})\n")  # Write the track details
                    position += 1  # Increment the position counter
                    
            messagebox.showinfo("Export Complete", f"Set exported to:\n{file_path}")  # Show a success message
            
        except Exception as e:  # Handle any exceptions during the export process
            messagebox.showerror("Export Error", f"Error exporting set: {e}")  # Show an error message
            
    def export_as_rekordbox(self):
        """Export the set as a Rekordbox .xml file"""
        if not self.set_tracks:  # Check if there are tracks in the set
            messagebox.showinfo("No Set", "No set to export.")  # Show a message if the set is empty
            return
            
        try:
            from quick_mix_exporter import export_to_rekordbox_xml  # Import the function to export tracks to Rekordbox XML
            
            file_path = filedialog.asksaveasfilename(  # Open a save dialog to get the file path for saving the XML
                defaultextension=".xml",  # Default file extension is .xml
                filetypes=[("XML files", "*.xml"), ("All files", "*.*")],  # Allow saving as XML or any file type
                title="Save as Rekordbox XML"  # Title of the save dialog
            )
            
            if not file_path:  # If no file path is selected, exit the function
                return
                
            # Format tracks for export
            export_tracks = []  # Initialize an empty list to hold formatted track data
            for track in self.set_tracks:  # Iterate over the tracks in the set
                export_tracks.append({  # Add each track's details in the required format
                    "track": track.get("track", ""),  # Get the track name or default to an empty string
                    "file_path": track.get("file_path", ""),  # Get the file path or default to an empty string
                    "cue_points": track.get("cue_points", [])  # Get the cue points or default to an empty list
                })
                
            # Export the XML
            export_to_rekordbox_xml(export_tracks, file_path)  # Call the function to export the tracks to Rekordbox XML
            messagebox.showinfo("Export Complete", f"Rekordbox XML exported to:\n{file_path}")  # Show a success message
            
        except ImportError:  # Handle the case where the required module is missing
            messagebox.showerror("Export Error", "Missing quick_mix_exporter module.")  # Show an error message
        except Exception as e:  # Handle any other exceptions
            messagebox.showerror("Export Error", f"Error exporting set: {e}")  # Show an error message with details

# Function to launch the set exporter in a new window
def launch_set_exporter():
    """Launch the set exporter in a new window"""
    window = tk.Toplevel()  # Create a new top-level window
    app = SetBuilderApp(window)  # Initialize the SetBuilderApp with the new window
    return window  # Return the new window

# Main entry point for testing
if __name__ == "__main__":
    root = tk.Tk()  # Create the root Tkinter window
    root.withdraw()  # Hide the root window
    app_window = launch_set_exporter()  # Launch the set exporter in a new window
    root.mainloop()  # Start the Tkinter event loop