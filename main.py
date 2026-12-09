#!/usr/bin/env python3
"""
CuePilot.AI - Automated Cue Point Creator for DJs
Entry point for the application.
(c) 2025 Tyshaun Moore (AphoticGRP). MIT License, see LICENSE.
"""

# Import necessary modules
import os  # Provides functions for interacting with the operating system
import sys  # Provides access to system-specific parameters and functions
import tkinter as tk  # GUI library for creating graphical interfaces
from tkinter import messagebox  # Provides messagebox dialogs for Tkinter
from datetime import datetime, timedelta  # Provides date and time manipulation utilities

# Add the current directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # Add the script's directory to the Python path

# Import custom modules
from cue_injector_gui import launch_cue_injector  # Function to launch the Cue Injector GUI
from set_exporter_gui import launch_set_exporter  # Function to launch the Set Exporter GUI
from library_scanner import analyze_track  # Function to analyze a single track

# Define the main application class
class CuePilotApp:
    def __init__(self, root):
        # Initialize the main application window
        self.root = root
        self.root.title("CuePilot.AI - AphoticGRP")  # Set the window title
        self.root.geometry("800x600")  # Set the window size
        self.root.configure(bg="#222222")  # Set the background color
        
        # Initialize subscription status
        self.is_trial = True  # Boolean indicating if the user is in trial mode
        self.trial_days_remaining = 14  # Number of trial days remaining
        self.subscription_tier = None  # Subscription tier (e.g., "Pro", "Standard")
        
        self.create_widgets()  # Create the GUI widgets
        self.show_splash_screen()  # Show the splash screen
        
    def create_widgets(self):
        # Create the header frame
        header_frame = tk.Frame(self.root, bg="#111111", height=60)  # Header frame with dark background
        header_frame.pack(fill="x")  # Fill horizontally
        
        # Add title label to the header
        title_label = tk.Label(header_frame, text="CuePilot.AI", 
                              font=("Arial", 20, "bold"), bg="#111111", fg="#ffffff")  # Title text
        title_label.pack(side="left", padx=20, pady=10)  # Position the label
        
        # Add subtitle label to the header
        subtitle_label = tk.Label(header_frame, text="by AphoticGRP", 
                                font=("Arial", 10), bg="#111111", fg="#888888")  # Subtitle text
        subtitle_label.pack(side="left", padx=5, pady=18)  # Position the label
        
        # Display subscription info
        sub_text = f"Trial: {self.trial_days_remaining} days remaining" if self.is_trial else f"Subscription: {self.subscription_tier}"  # Subscription text
        sub_label = tk.Label(header_frame, text=sub_text, 
                           font=("Arial", 10), bg="#111111", fg="#4CAF50")  # Subscription info label
        sub_label.pack(side="right", padx=20, pady=18)  # Position the label
        
        # Create the main content frame
        content_frame = tk.Frame(self.root, bg="#222222")  # Main content frame with dark background
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)  # Fill and expand
        
        # Define feature buttons
        features = [
            {"name": "Cue Injector", "desc": "Drag & drop cue points into Serato/Rekordbox", "command": self.open_cue_injector},
            {"name": "Perfect Set Builder", "desc": "AI-powered set creation from your library", "command": self.open_set_builder},
            {"name": "Quick Mix Suggestor", "desc": "Get 3-7 tracks that mix well together", "command": self.open_quick_mix},
            {"name": "Set Slicer", "desc": "Trim tracks for perfect DJ sets", "command": self.open_set_slicer},
            {"name": "Get It on the One", "desc": "Perfect grid alignment tool", "command": self.open_grid_alignment},
            {"name": "Energy Folders", "desc": "Smart organization by energy & time", "command": self.open_energy_folders}
        ]
        
        # Create feature buttons in a grid layout
        row, col = 0, 0  # Initialize grid position
        for feature in features:
            frame = tk.Frame(content_frame, bg="#333333", width=230, height=120, bd=1, relief="flat")  # Frame for each feature
            frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")  # Position the frame in the grid
            frame.grid_propagate(False)  # Prevent resizing
            
            # Add feature name label
            name_label = tk.Label(frame, text=feature["name"], font=("Arial", 14, "bold"), 
                                bg="#333333", fg="#ffffff")  # Feature name text
            name_label.pack(anchor="w", padx=10, pady=(10, 5))  # Position the label
            
            # Add feature description label
            desc_label = tk.Label(frame, text=feature["desc"], font=("Arial", 10), 
                               bg="#333333", fg="#cccccc", wraplength=210)  # Feature description text
            desc_label.pack(anchor="w", padx=10, pady=(0, 10))  # Position the label
            
            # Add "Open" button for the feature
            button = tk.Button(frame, text="Open", bg="#4CAF50", fg="#ffffff",
                              command=feature["command"])  # Button to open the feature
            button.pack(anchor="e", padx=10, pady=10)  # Position the button
            
            col += 1  # Move to the next column
            if col > 1:  # Move to the next row after two columns
                col = 0
                row += 1
        
        # Configure grid weights for equal spacing
        content_frame.grid_columnconfigure(0, weight=1)  # Equal width for column 0
        content_frame.grid_columnconfigure(1, weight=1)  # Equal width for column 1
        for i in range(3):  # Equal height for rows
            content_frame.grid_rowconfigure(i, weight=1)
        
        # Create the footer frame
        footer_frame = tk.Frame(self.root, bg="#111111", height=30)  # Footer frame with dark background
        footer_frame.pack(fill="x", side="bottom")  # Fill horizontally
        
        # Add footer text
        footer_text = "Copyright © 2025 AphoticGRP. All rights reserved."  # Footer text
        footer_label = tk.Label(footer_frame, text=footer_text, font=("Arial", 8), 
                              bg="#111111", fg="#888888")  # Footer label
        footer_label.pack(side="right", padx=10, pady=8)  # Position the label
        
    def show_splash_screen(self):
        """Optional splash screen implementation"""
        splash = tk.Toplevel(self.root)  # Create a new top-level window for the splash screen
        splash.title("")  # No title for the splash screen
        splash.geometry("400x300")  # Set the splash screen size
        splash.overrideredirect(True)  # Remove window decorations
        
        # Center the splash screen on the screen
        screen_width = splash.winfo_screenwidth()  # Get screen width
        screen_height = splash.winfo_screenheight()  # Get screen height
        x = (screen_width - 400) // 2  # Calculate x-coordinate for centering
        y = (screen_height - 300) // 2  # Calculate y-coordinate for centering
        splash.geometry(f"400x300+{x}+{y}")  # Set the splash screen position
        
        # Add logo and text to the splash screen
        frame = tk.Frame(splash, bg="#111111")  # Frame for splash content
        frame.pack(fill="both", expand=True)  # Fill and expand
        
        logo_text = tk.Label(frame, text="CuePilot.AI", font=("Arial", 24, "bold"), 
                          bg="#111111", fg="#ffffff")  # Logo text
        logo_text.pack(pady=(80, 10))  # Position the logo text
        
        brand_text = tk.Label(frame, text="by AphoticGRP", font=("Arial", 14), 
                           bg="#111111", fg="#4CAF50")  # Brand text
        brand_text.pack(pady=10)  # Position the brand text
        
        version_text = tk.Label(frame, text="version 0.9 (Beta)", font=("Arial", 10), 
                             bg="#111111", fg="#888888")  # Version text
        version_text.pack(pady=5)  # Position the version text
        
        # Close the splash screen after 2 seconds
        self.root.after(2000, splash.destroy)  # Schedule splash screen destruction
    
    # Feature launchers
    def open_cue_injector(self):
        launch_cue_injector()  # Launch the Cue Injector GUI
    
    def open_set_builder(self):
        launch_set_exporter()  # Launch the Set Exporter GUI
    
    def open_quick_mix(self):
        tk.messagebox.showinfo("Quick Mix Suggestor", "This feature will be available in the next update.")  # Placeholder for Quick Mix Suggestor
    
    def open_set_slicer(self):
        # Check if the feature is available based on subscription
        if self.is_trial or (self.subscription_tier and self.subscription_tier in ["Pro", "Standard"]):
            tk.messagebox.showinfo("Set Slicer", "This feature will be available in the next update.")  # Placeholder for Set Slicer
        else:
            tk.messagebox.showinfo("Pro Feature", "Please upgrade to access Set Slicer.")  # Prompt to upgrade
    
    def open_grid_alignment(self):
        # Check if the feature is available based on subscription
        if self.is_trial or (self.subscription_tier and self.subscription_tier == "Pro"):
            tk.messagebox.showinfo("Grid Alignment", "This Pro feature will be available in the next update.")  # Placeholder for Grid Alignment
        else:
            tk.messagebox.showinfo("Pro Feature", "Please upgrade to Pro to access Grid Alignment.")  # Prompt to upgrade
    
    def open_energy_folders(self):
        tk.messagebox.showinfo("Energy Folders", "This feature will be available in the next update.")  # Placeholder for Energy Folders

# Main function to start the application
def main():
    root = tk.Tk()  # Create the root Tkinter window
    app = CuePilotApp(root)  # Initialize the application
    root.mainloop()  # Start the Tkinter event loop

# Entry point for the script
if __name__ == "__main__":
    main()  # Call the main function