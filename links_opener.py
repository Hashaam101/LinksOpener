
import webbrowser
import time
import os
import sys
import argparse
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

# links_opener.py
"""
Read a text file of links (one per line) and open them in the default browser.
Supports both CLI and GUI modes.
"""

def _normalize_url(url: str) -> str:
    """Ensure URL has a scheme."""
    url = url.strip()
    if not url:
        return ''
    parsed = urlparse(url)
    if not parsed.scheme:
        url = 'http://' + url
    return url

def open_links_in_browser(file_path: str, delay: float = 0.4, first_in_new_window: bool = True, stop_event: Optional[threading.Event] = None):
    """
    Open links from a file in the default browser.

    Args:
        file_path (str): Path to the file containing links.
        delay (float): Delay between opening each link.
        first_in_new_window (bool): If True, opens the first link in a new window.
        stop_event (threading.Event, optional): Event to signal stopping.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Links file not found: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    links = [_normalize_url(l) for l in raw_lines if l.strip()]
    if not links:
        raise ValueError("No links found in file.")

    if first_in_new_window:
        webbrowser.open_new(links[0])
        if stop_event and stop_event.is_set(): return
        time.sleep(delay)
        remaining_links = links[1:]
    else:
        remaining_links = links

    for link in remaining_links:
        if stop_event and stop_event.is_set():
            break
        webbrowser.open_new_tab(link)
        time.sleep(delay)

class LinksOpenerGUI(tk.Tk):
    """A simple GUI for opening links from a file."""
    def __init__(self):
        super().__init__()
        self.title("Links Opener")
        self.resizable(False, False)

        frm = ttk.Frame(self, padding=12)
        frm.grid(row=0, column=0, sticky="nsew")

        # --- UI Elements ---
        # File selection
        ttk.Label(frm, text="Links file:").grid(row=0, column=0, sticky="w")
        default_links = Path('links.txt').resolve()
        self.file_var = tk.StringVar(value=str(default_links))
        self.file_entry = ttk.Entry(frm, textvariable=self.file_var, width=40)
        self.file_entry.grid(row=0, column=1, padx=(6, 6))
        ttk.Button(frm, text="Browse...", command=self.browse_file).grid(row=0, column=2)

        # Delay
        ttk.Label(frm, text="Delay (s):").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.delay_var = tk.DoubleVar(value=0.4)
        ttk.Spinbox(frm, from_=0.0, to=5.0, increment=0.1, textvariable=self.delay_var, width=8).grid(row=1, column=1, sticky="w", pady=(8, 0))

        # New window checkbox
        self.new_window_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frm, text="Open first link in new window", variable=self.new_window_var).grid(row=2, column=1, sticky="w", pady=(8, 0))

        # Buttons
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=(12, 0))
        self.start_btn = ttk.Button(btn_frame, text="Start", command=self.start_opening)
        self.start_btn.pack(side="left")
        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop_opening, state="disabled")
        self.stop_btn.pack(side="left", padx=(8, 0))

        # Status bar
        self.status_var = tk.StringVar(value="Idle")
        ttk.Label(frm, textvariable=self.status_var).grid(row=4, column=0, columnspan=3, sticky="w", pady=(8, 0))

        self._worker_thread = None
        self._stop_event = threading.Event()

    def browse_file(self):
        path = filedialog.askopenfilename(title="Select links file", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if path:
            self.file_var.set(path)

    def start_opening(self):
        file_path = self.file_var.get()
        if not os.path.isfile(file_path):
            messagebox.showerror("File Not Found", f"The file '{file_path}' was not found.")
            return

        delay = self.delay_var.get()
        first_in_new_window = self.new_window_var.get()

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_var.set("Running...")
        self._stop_event.clear()

        self._worker_thread = threading.Thread(
            target=self._run_worker,
            args=(file_path, delay, first_in_new_window),
            daemon=True
        )
        self._worker_thread.start()
        self.after(100, self._check_worker)

    def stop_opening(self):
        if self._worker_thread and self._worker_thread.is_alive():
            self._stop_event.set()
            self.status_var.set("Stopping...")
            self.stop_btn.config(state="disabled")

    def _run_worker(self, file_path, delay, first_in_new_window):
        try:
            open_links_in_browser(file_path, delay, first_in_new_window, self._stop_event)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
        finally:
            self.after(0, self._on_worker_finished)

    def _check_worker(self):
        if self._worker_thread and self._worker_thread.is_alive():
            self.after(100, self._check_worker)
        else:
            self._on_worker_finished()

    def _on_worker_finished(self):
        if self._stop_event.is_set():
            self.status_var.set("Stopped")
        else:
            self.status_var.set("Completed")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self._worker_thread = None

def main():
    """Main function to run CLI or GUI."""
    parser = argparse.ArgumentParser(description="Open links from a file in your browser.")
    parser.add_argument('file', nargs='?', default='links.txt', help="Path to the text file with one URL per line.")
    parser.add_argument("--nogui", action="store_true", help="Run in command-line mode instead of opening the GUI.")
    parser.add_argument("-d", "--delay", type=float, default=0.4, help="Delay (seconds) between opening links (CLI only).")
    parser.add_argument("--no-window", action="store_true", help="Do not open the first link in a new window (CLI only).")
    args = parser.parse_args()

    if args.nogui:
        # CLI Mode
        try:
            print(f"Opening links from: {args.file}")
            open_links_in_browser(
                file_path=args.file,
                delay=args.delay,
                first_in_new_window=not args.no_window
            )
            print("Done.")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # GUI Mode
        app = LinksOpenerGUI()
        app.mainloop()

if __name__ == '__main__':
    main()
