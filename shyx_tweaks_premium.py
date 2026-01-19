import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import sys
import subprocess
import ctypes
import winreg
import threading
from datetime import datetime
from typing import Dict, List, Set, Optional
import hashlib

# ============================================
# SHYX TWEAKS PREMIUM - GUI Application
# ============================================

class SHYXTweaksPremium:
    def __init__(self, root):
        self.root = root
        self.root.title("SHYX TWEAKS PREMIUM")
        self.root.geometry("950x800")
        self.root.resizable(False, False)
        self.root.configure(bg="#0a0a0a")
        
        # Center window
        self.center_window()
        
        # Initialize
        self.working_dir = os.path.join(os.environ.get('ProgramData', 'C:\\'), 'SHYX_TWEAKS')
        self.presets_dir = os.path.join(self.working_dir, 'presets')
        self.ensure_directories()
        
        self.tweaks = {}
        self.presets = {}
        self.tweak_vars = {}
        self.applied_tweaks = set()
        self.operation_in_progress = False
        
        # Load data
        self.load_config()
        self.load_presets()
        
        # Apply dark theme
        self.setup_style()
        
        # Build UI
        self.create_header()
        self.create_preset_section()
        self.create_main_content()
        self.create_controls()
        self.create_status_area()
        self.create_footer()
        
        # Load applied state
        self.load_applied_state()
    
    def ensure_directories(self):
        os.makedirs(self.working_dir, exist_ok=True)
        os.makedirs(self.presets_dir, exist_ok=True)
    
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        bg = "#0a0a0a"
        fg = "#ffffff"
        accent = "#0078d4"
        card_bg = "#1a1a1a"
        
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 10))
        style.configure("TCheckbutton", background=bg, foreground=fg, font=("Segoe UI", 9))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("TCombobox", fieldbackground=card_bg, foreground=fg)
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", font=("Segoe UI", 11), foreground="#aaaaaa")
        style.configure("Category.TLabel", font=("Segoe UI", 12, "bold"), foreground=accent)
        style.configure("Tweak.TLabel", font=("Segoe UI", 9))
        style.configure("Status.TLabel", font=("Consolas", 9), foreground="#00ff00")
        
        # Custom button styles
        style.configure("Accent.TButton", background=accent, foreground="white")
        style.map("Accent.TButton",
                  background=[("active", "#005a9e"), ("!disabled", accent)],
                  foreground=[("!disabled", "white")])
        
        style.configure("Danger.TButton", background="#d40000", foreground="white")
        style.map("Danger.TButton",
                  background=[("active", "#9e0000"), ("!disabled", "#d40000")],
                  foreground=[("!disabled", "white")])
    
    def create_header(self):
        header = ttk.Frame(self.root)
        header.pack(fill=tk.X, padx=25, pady=(20, 10))
        
        # Logo and Title
        logo_frame = ttk.Frame(header)
        logo_frame.pack(side=tk.LEFT)
        
        logo_canvas = tk.Canvas(logo_frame, width=40, height=40, bg="#0a0a0a", highlightthickness=0)
        logo_canvas.pack()
        logo_canvas.create_oval(5, 5, 35, 35, fill="#0078d4", outline="#0078d4")
        logo_canvas.create_text(20, 20, text="⚡", font=("Segoe UI", 16), fill="white")
        
        title_frame = ttk.Frame(header)
        title_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(15, 0))
        
        ttk.Label(title_frame, text="SHYX TWEAKS PREMIUM", style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(title_frame, text="Competitive Gaming Optimization", style="Subtitle.TLabel").pack(anchor=tk.W)
        
        # Version
        version_frame = ttk.Frame(header)
        version_frame.pack(side=tk.RIGHT)
        ttk.Label(version_frame, text="v2.1.0", style="Subtitle.TLabel").pack(anchor=tk.E)
        
        # Divider
        ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=25, pady=10)
    
    def create_preset_section(self):
        preset_frame = ttk.Frame(self.root)
        preset_frame.pack(fill=tk.X, padx=25, pady=(0, 15))
        
        ttk.Label(preset_frame, text="PRESETS:", style="Category.TLabel").pack(side=tk.LEFT, anchor=tk.W)
        
        # Preset dropdown
        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(
            preset_frame,
            textvariable=self.preset_var,
            values=["Custom"] + list(self.presets.keys()),
            state="readonly",
            width=25
        )
        self.preset_combo.pack(side=tk.LEFT, padx=(10, 5))
        self.preset_combo.set("Custom")
        self.preset_combo.bind("<<ComboboxSelected>>", self.on_preset_selected)
        
        # Load preset button
        ttk.Button(
            preset_frame,
            text="Load Preset",
            style="Accent.TButton",
            command=self.load_selected_preset
        ).pack(side=tk.LEFT, padx=5)
        
        # Refresh presets button
        ttk.Button(
            preset_frame,
            text="↻ Refresh",
            command=self.refresh_presets
        ).pack(side=tk.LEFT)
    
    def create_main_content(self):
        container = ttk.Frame(self.root)
        container.pack(fill=tk.BOTH, expand=True, padx=25, pady=10)
        
        # Create notebook for categories
        notebook = ttk.Notebook(container)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        categories = {
            "Power & Performance": [
                ("ultimate_perf", "Ultimate Performance Power Plan", "Enable Ultimate Performance power scheme"),
                ("cpu_priority", "CPU Priority Separation", "Optimize CPU priority distribution"),
                ("processor_perf", "Processor Performance", "Set processor performance to 100%"),
                ("hpet_disable", "HPET Disable", "Disable High Precision Event Timer"),
                ("core_parking", "Core Parking", "Disable CPU core parking")
            ],
            "CPU & Scheduler": [
                ("scheduler_tune", "Scheduler Tuning", "Optimize thread scheduling for gaming"),
                ("mmcss", "MMCSS Optimization", "Multimedia Class Scheduling tweaks"),
                ("priority_boost", "Priority Boost", "Increase foreground application priority"),
                ("timer_resolution", "Timer Resolution", "Set system timer to 0.5ms")
            ],
            "Input & USB Latency": [
                ("usb_suspend", "USB Selective Suspend", "Disable USB selective suspend"),
                ("mouse_perf", "Mouse Performance", "Optimize mouse sampling and buffer"),
                ("keyboard_filters", "Keyboard Filters", "Disable keyboard filters for faster input"),
                ("game_input", "Game Input Service", "Optimize Windows Game Input service"),
                ("hid_process", "HID Process Priority", "Increase HID process priority")
            ],
            "Graphics & Gaming": [
                ("game_mode", "Game Mode", "Enable Windows Game Mode"),
                ("game_bar", "Game Bar & DVR", "Disable Game Bar and recording features"),
                ("gpu_scheduling", "GPU Scheduling", "Enable hardware-accelerated GPU scheduling"),
                ("shader_cache", "Shader Cache", "Optimize shader cache behavior"),
                ("fullscreen_opt", "Fullscreen Optimizations", "Disable fullscreen optimizations")
            ],
            "Background Services": [
                ("sysmain", "SysMain Disable", "Disable SysMain (SuperFetch)"),
                ("search_index", "Search Indexing", "Disable Windows Search indexing"),
                ("background_apps", "Background Apps", "Limit background applications"),
                ("diagnostic_svc", "Diagnostic Services", "Disable diagnostic services")
            ],
            "Privacy & Telemetry": [
                ("telemetry", "Telemetry Reduction", "Reduce diagnostic data collection"),
                ("diagnostics", "Diagnostic Data", "Set diagnostic data to minimum"),
                ("tailored_exp", "Tailored Experiences", "Disable tailored experiences"),
                ("advertising_id", "Advertising ID", "Disable advertising ID"),
                ("activity_history", "Activity History", "Clear and disable activity history")
            ]
        }
        
        self.category_widgets = {}
        
        for category_name, tweak_list in categories.items():
            category_frame = ttk.Frame(notebook)
            notebook.add(category_frame, text=category_name)
            
            # Create canvas with scrollbar
            canvas = tk.Canvas(category_frame, bg="#1a1a1a", highlightthickness=0)
            scrollbar = ttk.Scrollbar(category_frame, orient=tk.VERTICAL, command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Add tweaks to this category
            self.category_widgets[category_name] = []
            for tweak_id, tweak_name, description in tweak_list:
                widget = self.create_tweak_row(scrollable_frame, tweak_id, tweak_name, description)
                self.category_widgets[category_name].append(widget)
            
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_tweak_row(self, parent, tweak_id, name, description):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, padx=5, pady=3)
        
        # Checkbox
        var = tk.BooleanVar()
        self.tweak_vars[tweak_id] = var
        cb = ttk.Checkbutton(frame, text=name, variable=var, style="TCheckbutton")
        cb.pack(side=tk.LEFT, anchor=tk.W, padx=(0, 15))
        
        # Description
        desc_label = ttk.Label(frame, text=description, style="Tweak.TLabel", wraplength=400)
        desc_label.pack(side=tk.LEFT, padx=(0, 20), fill=tk.X, expand=True)
        
        # Status indicator
        status_frame = ttk.Frame(frame)
        status_frame.pack(side=tk.RIGHT)
        
        status_canvas = tk.Canvas(status_frame, width=20, height=20, bg="#1a1a1a", highlightthickness=0)
        status_canvas.pack(side=tk.LEFT, padx=(0, 5))
        
        status_label = ttk.Label(status_frame, text="Not Applied", foreground="#ff5555", width=10)
        status_label.pack(side=tk.LEFT)
        
        # Store widget references
        widget = {
            'frame': frame,
            'var': var,
            'canvas': status_canvas,
            'label': status_label,
            'name': name,
            'id': tweak_id
        }
        
        # Draw initial status
        self.draw_status_indicator(widget)
        return widget
    
    def draw_status_indicator(self, widget):
        widget['canvas'].delete("all")
        if widget['id'] in self.applied_tweaks:
            color = "#55ff55"
            text = "Applied"
            fg = "#55ff55"
        else:
            color = "#ff5555"
            text = "Not Applied"
            fg = "#ff5555"
        
        widget['canvas'].create_oval(5, 5, 15, 15, fill=color, outline=color)
        widget['label'].config(text=text, foreground=fg)
    
    def create_controls(self):
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=25, pady=15)
        
        # Cleaner option
        self.cleaner_var = tk.BooleanVar()
        cleaner_frame = ttk.Frame(control_frame)
        cleaner_frame.pack(side=tk.LEFT)
        
        ttk.Checkbutton(
            cleaner_frame,
            text="Include System Cleaner",
            variable=self.cleaner_var,
            style="TCheckbutton"
        ).pack(side=tk.LEFT)
        
        ttk.Label(
            cleaner_frame,
            text="(Cleans temp files, caches)",
            style="Tweak.TLabel"
        ).pack(side=tk.LEFT, padx=(5, 0))
        
        # Buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(side=tk.RIGHT)
        
        self.apply_btn = ttk.Button(
            button_frame,
            text="APPLY SELECTED TWEAKS",
            style="Accent.TButton",
            command=self.apply_tweaks
        )
        self.apply_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.revert_btn = ttk.Button(
            button_frame,
            text="REVERT SELECTED TWEAKS",
            style="Danger.TButton",
            command=self.revert_tweaks
        )
        self.revert_btn.pack(side=tk.LEFT)
    
    def create_status_area(self):
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=(0, 15))
        
        ttk.Label(status_frame, text="OPERATION LOG:", style="Category.TLabel").pack(anchor=tk.W)
        
        self.log_text = tk.Text(
            status_frame,
            height=10,
            bg="#1a1a1a",
            fg="#ffffff",
            font=("Consolas", 9),
            insertbackground="white",
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Add scrollbar to log
        scrollbar = ttk.Scrollbar(self.log_text, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
    
    def create_footer(self):
        footer = ttk.Frame(self.root)
        footer.pack(fill=tk.X, padx=25, pady=(0, 10))
        
        # Copyright
        ttk.Label(footer, text="© SHYX TWEAKS", style="Tweak.TLabel").pack(side=tk.LEFT)
        
        # Watermark
        watermark = tk.Label(
            self.root,
            text="SHYX TWEAKS PREMIUM",
            font=("Segoe UI", 36),
            fg="#0a0a0a",
            bg="#0a0a0a"
        )
        watermark.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def load_config(self):
        config_path = os.path.join(self.working_dir, "config.json")
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                self.tweaks = config.get('tweaks', {})
                self.log_message("Configuration loaded successfully")
        except Exception as e:
            self.log_message(f"Error loading config: {str(e)}", success=False)
            self.tweaks = {}
    
    def load_presets(self):
        self.presets = {}
        try:
            for file in os.listdir(self.presets_dir):
                if file.endswith('.json'):
                    preset_path = os.path.join(self.presets_dir, file)
                    with open(preset_path, 'r') as f:
                        preset_data = json.load(f)
                        preset_name = preset_data.get('name', file.replace('.json', ''))
                        self.presets[preset_name] = preset_data
            
            # Update preset dropdown if it exists
            if hasattr(self, 'preset_combo'):
                self.preset_combo['values'] = ["Custom"] + list(self.presets.keys())
            
            self.log_message(f"Loaded {len(self.presets)} presets")
        except Exception as e:
            self.log_message(f"Error loading presets: {str(e)}", success=False)
    
    def load_applied_state(self):
        state_path = os.path.join(self.working_dir, "applied_state.json")
        try:
            with open(state_path, 'r') as f:
                self.applied_tweaks = set(json.load(f))
                self.update_all_status_indicators()
            self.log_message("Applied state loaded")
        except:
            self.applied_tweaks = set()
    
    def save_applied_state(self):
        state_path = os.path.join(self.working_dir, "applied_state.json")
        with open(state_path, 'w') as f:
            json.dump(list(self.applied_tweaks), f)
    
    def update_all_status_indicators(self):
        for category, widgets in self.category_widgets.items():
            for widget in widgets:
                self.draw_status_indicator(widget)
    
    def log_message(self, message, success=True):
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = "#55ff55" if success else "#ff5555"
        prefix = "[+]" if success else "[-]"
        
        self.log_text.insert(tk.END, f"{timestamp} {prefix} {message}\n")
        self.log_text.see(tk.END)
        self.log_text.update()
    
    def create_restore_point(self):
        try:
            self.log_message("Creating system restore point...")
            
            # Check if System Restore is enabled
            $check = subprocess.run(
                ["powershell", "-Command", "Get-ComputerRestorePoint"],
                capture_output=True,
                text=True,
                shell=True
            )
            
            # Create restore point
            result = subprocess.run([
                "powershell", "-Command",
                "Checkpoint-Computer -Description 'SHYX TWEAKS PREMIUM' -RestorePointType MODIFY_SETTINGS"
            ], capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                self.log_message("✓ Restore point created successfully")
                return True
            else:
                self.log_message("✗ Failed to create restore point", success=False)
                self.log_message(f"Error: {result.stderr}", success=False)
                return False
                
        except Exception as e:
            self.log_message(f"✗ Error creating restore point: {str(e)}", success=False)
            return False
    
    def set_buttons_state(self, enabled):
        state = tk.NORMAL if enabled else tk.DISABLED
        self.apply_btn.config(state=state)
        self.revert_btn.config(state=state)
        self.operation_in_progress = not enabled
    
    def apply_tweaks(self):
        if self.operation_in_progress:
            return
        
        selected = [tweak_id for tweak_id, var in self.tweak_vars.items() if var.get()]
        if not selected:
            messagebox.showinfo("No Selection", "Please select at least one tweak to apply.")
            return
        
        if not messagebox.askyesno(
            "Confirm Application",
            f"Apply {len(selected)} selected tweaks?\n\n"
            "A system restore point will be created first.\n"
            "This process may take a few minutes."
        ):
            return
        
        self.set_buttons_state(False)
        self.log_message("=" * 60)
        self.log_message("Starting tweak application process...")
        
        thread = threading.Thread(target=self._apply_tweaks_thread, args=(selected,))
        thread.daemon = True
        thread.start()
    
    def _apply_tweaks_thread(self, selected):
        # Create restore point
        if self.create_restore_point():
            applied_count = 0
            
            for tweak_id in selected:
                try:
                    self.log_message(f"Applying: {self.get_tweak_name(tweak_id)}")
                    
                    # Apply the tweak
                    if self.apply_single_tweak(tweak_id, apply=True):
                        self.applied_tweaks.add(tweak_id)
                        self.root.after(0, lambda tid=tweak_id: self.update_tweak_status(tid, True))
                        self.log_message(f"✓ Applied: {self.get_tweak_name(tweak_id)}")
                        applied_count += 1
                    else:
                        self.log_message(f"✗ Failed: {self.get_tweak_name(tweak_id)}", success=False)
                        
                except Exception as e:
                    self.log_message(f"✗ Error applying {tweak_id}: {str(e)}", success=False)
            
            # Run cleaner if selected
            if self.cleaner_var.get():
                self.run_system_cleaner()
            
            self.log_message(f"✓ Process complete. Applied {applied_count}/{len(selected)} tweaks.")
            self.root.after(0, lambda: messagebox.showinfo(
                "Complete",
                f"Applied {applied_count} tweaks successfully!\n\n"
                "Some changes may require a restart to take full effect."
            ))
        else:
            self.log_message("✗ Operation aborted due to restore point failure", success=False)
            self.root.after(0, lambda: messagebox.showwarning(
                "Warning",
                "Failed to create restore point. Operation aborted for safety."
            ))
        
        self.root.after(0, lambda: self.set_buttons_state(True))
    
    def revert_tweaks(self):
        if self.operation_in_progress:
            return
        
        selected = [tweak_id for tweak_id, var in self.tweak_vars.items() if var.get()]
        to_revert = [tweak_id for tweak_id in selected if tweak_id in self.applied_tweaks]
        
        if not to_revert:
            messagebox.showinfo("No Applied Tweaks", "No applied tweaks selected for reversion.")
            return
        
        if not messagebox.askyesno(
            "Confirm Reversion",
            f"Revert {len(to_revert)} selected tweaks?\n\n"
            "This will restore original system settings."
        ):
            return
        
        self.set_buttons_state(False)
        self.log_message("=" * 60)
        self.log_message("Starting tweak reversion process...")
        
        thread = threading.Thread(target=self._revert_tweaks_thread, args=(to_revert,))
        thread.daemon = True
        thread.start()
    
    def _revert_tweaks_thread(self, to_revert):
        reverted_count = 0
        
        for tweak_id in to_revert:
            try:
                self.log_message(f"Reverting: {self.get_tweak_name(tweak_id)}")
                
                if self.apply_single_tweak(tweak_id, apply=False):
                    self.applied_tweaks.discard(tweak_id)
                    self.root.after(0, lambda tid=tweak_id: self.update_tweak_status(tid, False))
                    self.log_message(f"✓ Reverted: {self.get_tweak_name(tweak_id)}")
                    reverted_count += 1
                else:
                    self.log_message(f"✗ Failed to revert: {self.get_tweak_name(tweak_id)}", success=False)
                    
            except Exception as e:
                self.log_message(f"✗ Error reverting {tweak_id}: {str(e)}", success=False)
        
        self.log_message(f"✓ Reversion complete. Reverted {reverted_count}/{len(to_revert)} tweaks.")
        self.root.after(0, lambda: messagebox.showinfo(
            "Complete",
            f"Reverted {reverted_count} tweaks successfully!"
        ))
        self.root.after(0, lambda: self.set_buttons_state(True))
    
    def update_tweak_status(self, tweak_id, applied):
        for category, widgets in self.category_widgets.items():
            for widget in widgets:
                if widget['id'] == tweak_id:
                    if applied:
                        self.applied_tweaks.add(tweak_id)
                    else:
                        self.applied_tweaks.discard(tweak_id)
                    self.draw_status_indicator(widget)
                    break
        
        self.save_applied_state()
    
    def get_tweak_name(self, tweak_id):
        for category, widgets in self.category_widgets.items():
            for widget in widgets:
                if widget['id'] == tweak_id:
                    return widget['name']
        return tweak_id
    
    def on_preset_selected(self, event):
        preset_name = self.preset_var.get()
        if preset_name != "Custom":
            self.log_message(f"Selected preset: {preset_name}")
    
    def load_selected_preset(self):
        preset_name = self.preset_var.get()
        if preset_name == "Custom":
            messagebox.showinfo("Custom Mode", "You are in custom mode. Select tweaks individually.")
            return
        
        if preset_name not in self.presets:
            messagebox.showerror("Error", f"Preset '{preset_name}' not found.")
            return
        
        preset = self.presets[preset_name]
        tweak_ids = preset.get('tweaks', [])
        
        # Clear all selections first
        for var in self.tweak_vars.values():
            var.set(False)
        
        # Select tweaks from preset
        selected_count = 0
        for tweak_id in tweak_ids:
            if tweak_id in self.tweak_vars:
                self.tweak_vars[tweak_id].set(True)
                selected_count += 1
        
        self.log_message(f"Loaded preset '{preset_name}' with {selected_count} tweaks")
        messagebox.showinfo(
            "Preset Loaded",
            f"Loaded '{preset_name}' preset.\n\n"
            f"Description: {preset.get('description', '')}\n"
            f"Selected {selected_count} tweaks.\n\n"
            "Click 'APPLY SELECTED TWEAKS' to apply them."
        )
    
    def refresh_presets(self):
        self.load_presets()
        self.log_message("Presets refreshed")
    
    def run_system_cleaner(self):
        self.log_message("Running system cleaner...")
        
        try:
            # Temp directories to clean
            temp_dirs = [
                os.environ.get('TEMP', ''),
                os.environ.get('WINDIR', '') + '\\Temp',
                os.environ.get('LOCALAPPDATA', '') + '\\Temp',
                os.environ.get('LOCALAPPDATA', '') + '\\CrashDumps',
                os.environ.get('APPDATA', '') + '\\..\\Local\\Temp'
            ]
            
            # Cache directories
            cache_dirs = [
                os.environ.get('LOCALAPPDATA', '') + '\\NVIDIA\\DXCache',
                os.environ.get('LOCALAPPDATA', '') + '\\AMD\\DxCache',
                os.environ.get('LOCALAPPDATA', '') + '\\Microsoft\\Windows\\INetCache',
                os.environ.get('LOCALAPPDATA', '') + '\\Microsoft\\Edge\\User Data\\Default\\Cache',
                os.environ.get('LOCALAPPDATA', '') + '\\Google\\Chrome\\User Data\\Default\\Cache'
            ]
            
            cleaned_files = 0
            cleaned_size = 0
            
            for dir_path in temp_dirs + cache_dirs:
                if os.path.exists(dir_path):
                    for root, dirs, files in os.walk(dir_path):
                        for file in files:
                            try:
                                file_path = os.path.join(root, file)
                                if file.endswith(('.tmp', '.temp', '.log', '.cache', '.dmp')):
                                    file_size = os.path.getsize(file_path)
                                    os.remove(file_path)
                                    cleaned_files += 1
                                    cleaned_size += file_size
                            except:
                                continue
            
            # Clear Windows Event Logs (older than 7 days)
            try:
                subprocess.run([
                    "powershell", "-Command",
                    "Get-EventLog -LogName Application, System | Where-Object {$_.TimeGenerated -lt (Get-Date).AddDays(-7)} | Clear-EventLog"
                ], shell=True, capture_output=True)
            except:
                pass
            
            self.log_message(f"✓ Cleaner completed: {cleaned_files} files ({cleaned_size//1024//1024} MB)")
            
        except Exception as e:
            self.log_message(f"✗ Cleaner error: {str(e)}", success=False)
    
    def apply_single_tweak(self, tweak_id, apply=True):
        try:
            if tweak_id == "ultimate_perf":
                return self.toggle_power_plan(apply)
            elif tweak_id == "cpu_priority":
                return self.toggle_cpu_priority(apply)
            elif tweak_id == "processor_perf":
                return self.toggle_processor_perf(apply)
            elif tweak_id == "hpet_disable":
                return self.toggle_hpet(apply)
            elif tweak_id == "core_parking":
                return self.toggle_core_parking(apply)
            elif tweak_id == "game_mode":
                return self.toggle_game_mode(apply)
            elif tweak_id == "game_bar":
                return self.toggle_game_bar(apply)
            elif tweak_id == "telemetry":
                return self.toggle_telemetry(apply)
            elif tweak_id == "sysmain":
                return self.toggle_sysmain(apply)
            elif tweak_id == "usb_suspend":
                return self.toggle_usb_suspend(apply)
            elif tweak_id == "gpu_scheduling":
                return self.toggle_gpu_scheduling(apply)
            elif tweak_id == "search_index":
                return self.toggle_search_index(apply)
            elif tweak_id == "background_apps":
                return self.toggle_background_apps(apply)
            elif tweak_id == "diagnostics":
                return self.toggle_diagnostics(apply)
            elif tweak_id == "tailored_exp":
                return self.toggle_tailored_exp(apply)
            elif tweak_id == "advertising_id":
                return self.toggle_advertising_id(apply)
            elif tweak_id == "activity_history":
                return self.toggle_activity_history(apply)
            elif tweak_id == "mmcss":
                return self.toggle_mmcss(apply)
            elif tweak_id == "game_input":
                return self.toggle_game_input(apply)
            else:
                # Generic registry tweak based on config
                return self.apply_registry_tweak(tweak_id, apply)
                
        except Exception as e:
            self.log_message(f"Error in tweak {tweak_id}: {str(e)}", success=False)
            return False
    
    # ============================================
    # TWEAK IMPLEMENTATIONS
    # ============================================
    
    def toggle_power_plan(self, apply):
        if apply:
            result = subprocess.run(
                ['powercfg', '/setactive', 'e9a42b02-d5df-448d-aa00-03f14749eb61'],
                capture_output=True,
                shell=True
            )
        else:
            result = subprocess.run(
                ['powercfg', '/setactive', '381b4222-f694-41f0-9685-ff5bb260df2e'],
                capture_output=True,
                shell=True
            )
        return result.returncode == 0
    
    def toggle_cpu_priority(self, apply):
        try:
            key = r"SYSTEM\CurrentControlSet\Control\PriorityControl"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "Win32PrioritySeparation", 0, winreg.REG_DWORD, 38)
                else:
                    winreg.SetValueEx(regkey, "Win32PrioritySeparation", 0, winreg.REG_DWORD, 2)
            return True
        except:
            return False
    
    def toggle_processor_perf(self, apply):
        try:
            key = r"SYSTEM\CurrentControlSet\Control\Power\PowerSettings\54533251-82be-4824-96c1-47b60b740d00\bc5038f7-23e0-4960-96da-33abaf5935ec"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "Attributes", 0, winreg.REG_DWORD, 2)
                else:
                    winreg.SetValueEx(regkey, "Attributes", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_hpet(self, apply):
        try:
            if apply:
                subprocess.run(['bcdedit', '/set', 'disabledynamictick', 'yes'], shell=True, capture_output=True)
                subprocess.run(['bcdedit', '/set', 'useplatformclock', 'no'], shell=True, capture_output=True)
            else:
                subprocess.run(['bcdedit', '/set', 'disabledynamictick', 'no'], shell=True, capture_output=True)
                subprocess.run(['bcdedit', '/set', 'useplatformclock', 'yes'], shell=True, capture_output=True)
            return True
        except:
            return False
    
    def toggle_core_parking(self, apply):
        try:
            key = r"SYSTEM\CurrentControlSet\Control\Power\PowerSettings\54533251-82be-4824-96c1-47b60b740d00\0cc5b647-c1df-4637-891a-dec35c318583"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "Attributes", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(regkey, "Attributes", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_game_mode(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\GameBar"
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "AllowAutoGameMode", 0, winreg.REG_DWORD, 1)
                    winreg.SetValueEx(regkey, "AutoGameModeEnabled", 0, winreg.REG_DWORD, 1)
                else:
                    winreg.SetValueEx(regkey, "AllowAutoGameMode", 0, winreg.REG_DWORD, 0)
                    winreg.SetValueEx(regkey, "AutoGameModeEnabled", 0, winreg.REG_DWORD, 0)
            return True
        except:
            return False
    
    def toggle_game_bar(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR"
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "AppCaptureEnabled", 0, winreg.REG_DWORD, 0)
                    winreg.SetValueEx(regkey, "AudioCaptureEnabled", 0, winreg.REG_DWORD, 0)
                    winreg.SetValueEx(regkey, "CursorCaptureEnabled", 0, winreg.REG_DWORD, 0)
                    winreg.SetValueEx(regkey, "HistoricalCaptureEnabled", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(regkey, "AppCaptureEnabled", 0, winreg.REG_DWORD, 1)
                    winreg.SetValueEx(regkey, "AudioCaptureEnabled", 0, winreg.REG_DWORD, 1)
                    winreg.SetValueEx(regkey, "CursorCaptureEnabled", 0, winreg.REG_DWORD, 1)
                    winreg.SetValueEx(regkey, "HistoricalCaptureEnabled", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_telemetry(self, apply):
        try:
            key = r"SOFTWARE\Policies\Microsoft\Windows\DataCollection"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "AllowTelemetry", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.DeleteValue(regkey, "AllowTelemetry")
            return True
        except:
            return False
    
    def toggle_sysmain(self, apply):
        service = "SysMain"
        try:
            if apply:
                subprocess.run(['sc', 'config', service, 'start=', 'disabled'], shell=True, capture_output=True)
                subprocess.run(['sc', 'stop', service], shell=True, capture_output=True)
            else:
                subprocess.run(['sc', 'config', service, 'start=', 'auto'], shell=True, capture_output=True)
                subprocess.run(['sc', 'start', service], shell=True, capture_output=True)
            return True
        except:
            return False
    
    def toggle_usb_suspend(self, apply):
        try:
            key = r"SYSTEM\CurrentControlSet\Control\Power"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "HibernateEnabled", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(regkey, "HibernateEnabled", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_gpu_scheduling(self, apply):
        try:
            key = r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "HwSchMode", 0, winreg.REG_DWORD, 2)
                else:
                    winreg.SetValueEx(regkey, "HwSchMode", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_search_index(self, apply):
        service = "WSearch"
        try:
            if apply:
                subprocess.run(['sc', 'config', service, 'start=', 'disabled'], shell=True, capture_output=True)
                subprocess.run(['sc', 'stop', service], shell=True, capture_output=True)
            else:
                subprocess.run(['sc', 'config', service, 'start=', 'auto'], shell=True, capture_output=True)
                subprocess.run(['sc', 'start', service], shell=True, capture_output=True)
            return True
        except:
            return False
    
    def toggle_background_apps(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "GlobalUserDisabled", 0, winreg.REG_DWORD, 1)
                else:
                    winreg.SetValueEx(regkey, "GlobalUserDisabled", 0, winreg.REG_DWORD, 0)
            return True
        except:
            return False
    
    def toggle_diagnostics(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "AllowTelemetry", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(regkey, "AllowTelemetry", 0, winreg.REG_DWORD, 3)
            return True
        except:
            return False
    
    def toggle_tailored_exp(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Privacy"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "TailoredExperiencesWithDiagnosticDataEnabled", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(regkey, "TailoredExperiencesWithDiagnosticDataEnabled", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_advertising_id(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\AdvertisingInfo"
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "Enabled", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(regkey, "Enabled", 0, winreg.REG_DWORD, 1)
            return True
        except:
            return False
    
    def toggle_activity_history(self, apply):
        try:
            key = r"SOFTWARE\Policies\Microsoft\Windows\System"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "PublishUserActivities", 0, winreg.REG_DWORD, 0)
                    winreg.SetValueEx(regkey, "UploadUserActivities", 0, winreg.REG_DWORD, 0)
                else:
                    winreg.DeleteValue(regkey, "PublishUserActivities")
                    winreg.DeleteValue(regkey, "UploadUserActivities")
            return True
        except:
            return False
    
    def toggle_mmcss(self, apply):
        try:
            key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"
            with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_WRITE) as regkey:
                if apply:
                    winreg.SetValueEx(regkey, "SystemResponsiveness", 0, winreg.REG_DWORD, 0)
                    winreg.SetValueEx(regkey, "NetworkThrottlingIndex", 0, winreg.REG_DWORD, 0xFFFFFFFF)
                else:
                    winreg.DeleteValue(regkey, "SystemResponsiveness")
                    winreg.DeleteValue(regkey, "NetworkThrottlingIndex")
            return True
        except:
            return False
    
    def toggle_game_input(self, apply):
        service = "GameInputSvc"
        try:
            if apply:
                subprocess.run(['sc', 'config', service, 'start=', 'disabled'], shell=True, capture_output=True)
                subprocess.run(['sc', 'stop', service], shell=True, capture_output=True)
            else:
                subprocess.run(['sc', 'config', service, 'start=', 'demand'], shell=True, capture_output=True)
            return True
        except:
            return False
    
    def apply_registry_tweak(self, tweak_id, apply):
        # Generic registry tweak application based on config
        if tweak_id in self.tweaks:
            tweak = self.tweaks[tweak_id]
            try:
                for reg_path, values in tweak.get('registry', {}).items():
                    for value_name, value_data in values.items():
                        hive, path = reg_path.split('\\', 1)
                        hive_map = {
                            'HKLM': winreg.HKEY_LOCAL_MACHINE,
                            'HKCU': winreg.HKEY_CURRENT_USER,
                            'HKCR': winreg.HKEY_CLASSES_ROOT
                        }
                        
                        if hive in hive_map:
                            with winreg.CreateKeyEx(hive_map[hive], path, 0, winreg.KEY_WRITE) as regkey:
                                if apply:
                                    data_type = value_data.get('type', 'REG_DWORD')
                                    value = value_data.get('apply')
                                    
                                    if data_type == 'REG_DWORD':
                                        winreg.SetValueEx(regkey, value_name, 0, winreg.REG_DWORD, int(value))
                                    elif data_type == 'REG_SZ':
                                        winreg.SetValueEx(regkey, value_name, 0, winreg.REG_SZ, str(value))
                                else:
                                    revert_value = value_data.get('revert')
                                    if revert_value is not None:
                                        data_type = value_data.get('type', 'REG_DWORD')
                                        if data_type == 'REG_DWORD':
                                            winreg.SetValueEx(regkey, value_name, 0, winreg.REG_DWORD, int(revert_value))
                                        elif data_type == 'REG_SZ':
                                            winreg.SetValueEx(regkey, value_name, 0, winreg.REG_SZ, str(revert_value))
                                    else:
                                        try:
                                            winreg.DeleteValue(regkey, value_name)
                                        except:
                                            pass
                return True
            except Exception as e:
                self.log_message(f"Registry error for {tweak_id}: {str(e)}", success=False)
                return False
        return False

# ============================================
# MAIN ENTRY POINT
# ============================================

def main():
    # Check for admin rights
    if not ctypes.windll.shell32.IsUserAnAdmin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
        sys.exit()
    
    root = tk.Tk()
    app = SHYXTweaksPremium(root)
    root.mainloop()

if __name__ == "__main__":
    main()