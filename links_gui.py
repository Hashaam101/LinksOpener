"""Simple Tkinter GUI wrapper for LinksOpener.open_links

Features:
- Pick a links file (default links.txt)
- Set delay between opening links
- Option to open first link in a new window (on/off)
- Start button runs opening in a background thread and shows status
"""
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import sys

try:
    from links_opener import open_links
except Exception:
    try:
        from LinksOpener.links_opener import open_links
    except Exception:
        raise


class LinksOpenerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Links Opener")
        self.resizable(False, False)

        frm = ttk.Frame(self, padding=12)
        frm.grid(row=0, column=0, sticky="nsew")

        # File selection
        ttk.Label(frm, text="Links file:").grid(row=0, column=0, sticky="w")
        # Default links file: prefer a links.txt next to this script so GUI works when
        # launched from a different working directory.
        default_links = (Path(__file__).resolve().parent / 'links.txt')
        default_value = str(default_links) if default_links.exists() else 'links.txt'
        self.file_var = tk.StringVar(value=default_value)
        self.file_entry = ttk.Entry(frm, textvariable=self.file_var, width=40)
        self.file_entry.grid(row=0, column=1, padx=(6, 6))
        ttk.Button(frm, text="Browse...", command=self.browse_file).grid(row=0, column=2)

        # Delay
        ttk.Label(frm, text="Delay (s):").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.delay_var = tk.DoubleVar(value=0.4)
        self.delay_spin = ttk.Spinbox(frm, from_=0.0, to=5.0, increment=0.1, textvariable=self.delay_var, width=8)
        self.delay_spin.grid(row=1, column=1, sticky="w", pady=(8, 0))

        # Open in new window toggle
        self.new_window_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frm, text="Open first link in new window", variable=self.new_window_var).grid(row=2, column=1, sticky="w", pady=(8, 0))

        # Buttons
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=(12, 0))
        self.start_btn = ttk.Button(btn_frame, text="Start", command=self.start)
        self.start_btn.pack(side="left")
        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop, state="disabled")
        self.stop_btn.pack(side="left", padx=(8, 0))

        # Status
        self.status_var = tk.StringVar(value="Idle")
        ttk.Label(frm, textvariable=self.status_var).grid(row=4, column=0, columnspan=3, sticky="w", pady=(8, 0))

        self._worker = None
        self._stop_event = threading.Event()

    def browse_file(self):
        path = filedialog.askopenfilename(title="Select links file", filetypes=[("Text files","*.txt"), ("All files","*.*")])
        if path:
            self.file_var.set(path)

    def start(self):
        path = Path(self.file_var.get())
        if not path.exists():
            messagebox.showerror("File not found", f"Links file not found: {path}")
            return

        try:
            delay = float(self.delay_var.get())
        except Exception:
            messagebox.showerror("Invalid value", "Delay must be a number")
            return

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_var.set("Running...")
        self._stop_event.clear()

        # Run open_links in background thread
        self._worker = threading.Thread(target=self._run_open_links, args=(str(path), delay, self.new_window_var.get()), daemon=True)
        self._worker.start()
        # monitor worker
        self.after(200, self._check_worker)

    def stop(self):
        # The core function is not cancelable; we set a flag and inform the user.
        self._stop_event.set()
        self.status_var.set("Stop requested — please wait for current tab to open")
        self.stop_btn.config(state="disabled")

    def _run_open_links(self, file_path: str, delay: float, first_in_new_window: bool):
        try:
            if first_in_new_window:
                open_links(file_path, delay=delay)
            else:
                # emulate 'no window' by opening all as tabs
                from links_opener import _normalize_url
                import webbrowser
                import time
                with open(file_path, 'r', encoding='utf-8') as f:
                    raw = f.readlines()
                links = [_normalize_url(l) for l in raw]
                links = [l for l in links if l]
                for url in links:
                    if self._stop_event.is_set():
                        break
                    webbrowser.open_new_tab(url)
                    time.sleep(delay)
        except Exception as exc:
            # show error on main thread
            self.after(0, lambda: messagebox.showerror("Error", str(exc)))
        finally:
            self.after(0, self._on_finished)

    def _check_worker(self):
        if self._worker is None:
            return
        if self._worker.is_alive():
            # still running
            self.after(200, self._check_worker)
        else:
            self._on_finished()

    def _on_finished(self):
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        if self._stop_event.is_set():
            self.status_var.set("Stopped")
        else:
            self.status_var.set("Completed")


if __name__ == '__main__':
    app = LinksOpenerGUI()
    app.mainloop()
