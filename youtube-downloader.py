import os
import re
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import imageio_ffmpeg
import yt_dlp


def strip_ansi(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


class YouTubeDownloaderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("YouTube Downloader (yt-dlp)")
        self.root.geometry("620x300")
        self.root.resizable(False, False)

        self.default_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        self.url_var = tk.StringVar()
        self.folder_var = tk.StringVar(value=self.default_dir)
        self.mode_var = tk.StringVar(value="Video (MP4)")
        self.status_var = tk.StringVar(value="Ready")
        self.progress_var = tk.DoubleVar(value=0.0)

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 14, "pady": 6}

        # URL input
        ttk.Label(self.root, text="YouTube URL:").grid(row=0, column=0, sticky="w", **pad)
        url_entry = ttk.Entry(self.root, textvariable=self.url_var, width=56)
        url_entry.grid(row=0, column=1, columnspan=2, sticky="ew", padx=(0, 14), pady=6)

        # Output folder
        ttk.Label(self.root, text="Save To:").grid(row=1, column=0, sticky="w", **pad)
        folder_entry = ttk.Entry(self.root, textvariable=self.folder_var, width=44)
        folder_entry.grid(row=1, column=1, sticky="ew", pady=6)
        ttk.Button(self.root, text="Browse...", command=self._choose_folder).grid(
            row=1, column=2, padx=(8, 14), pady=6
        )

        # Format / mode selector
        ttk.Label(self.root, text="Format:").grid(row=2, column=0, sticky="w", **pad)
        mode_combo = ttk.Combobox(
            self.root,
            textvariable=self.mode_var,
            values=["Video (MP4)", "Audio Only (MP3)"],
            state="readonly",
            width=22,
        )
        mode_combo.grid(row=2, column=1, sticky="w", pady=6)

        # Progress bar
        self.progress_bar = ttk.Progressbar(
            self.root, variable=self.progress_var, maximum=100, length=580
        )
        self.progress_bar.grid(row=3, column=0, columnspan=3, padx=14, pady=(14, 4))

        # Status label
        status_label = ttk.Label(
            self.root, textvariable=self.status_var, wraplength=580, justify="left"
        )
        status_label.grid(row=4, column=0, columnspan=3, sticky="w", padx=14, pady=2)

        # Download button
        self.download_btn = ttk.Button(
            self.root, text="Download", command=self._start_download
        )
        self.download_btn.grid(row=5, column=0, columnspan=3, pady=14)

    def _choose_folder(self):
        selected = filedialog.askdirectory(initialdir=self.folder_var.get() or self.default_dir)
        if selected:
            self.folder_var.set(selected)

    def _progress_hook(self, d: dict):
        status = d.get("status")
        if status == "downloading":
            pct_str = strip_ansi(d.get("_percent_str", "0%")).replace("%", "").strip()
            speed = strip_ansi(d.get("_speed_str", "N/A")).strip()
            eta = strip_ansi(d.get("_eta_str", "N/A")).strip()
            try:
                pct = float(pct_str)
            except ValueError:
                pct = 0.0
            self.root.after(
                0,
                lambda p=pct, s=speed, e=eta: (
                    self.progress_var.set(p),
                    self.status_var.set(f"Downloading: {p:.1f}%  |  Speed: {s}  |  ETA: {e}"),
                ),
            )
        elif status == "finished":
            self.root.after(
                0,
                lambda: (
                    self.progress_var.set(100.0),
                    self.status_var.set("Processing / merging file..."),
                ),
            )

    def _build_ydl_opts(self, output_dir: str) -> dict:
        outtmpl = os.path.join(output_dir, "%(title)s.%(ext)s")
        base_opts = {
            "outtmpl": outtmpl,
            "noplaylist": True,
            "progress_hooks": [self._progress_hook],
            "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
            "quiet": True,
            "no_warnings": True,
        }

        if self.mode_var.get() == "Audio Only (MP3)":
            base_opts.update(
                {
                    "format": "bestaudio/best",
                    "postprocessors": [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "192",
                        }
                    ],
                }
            )
        else:
            base_opts.update(
                {
                    "format": "bestvideo+bestaudio/best",
                    "merge_output_format": "mp4",
                }
            )

        return base_opts

    def _start_download(self):
        url = self.url_var.get().strip()
        output_dir = self.folder_var.get().strip()

        if not url:
            messagebox.showwarning("Missing URL", "Please enter a YouTube video URL.")
            return

        if not output_dir:
            messagebox.showwarning("Missing Folder", "Please choose a destination folder.")
            return

        os.makedirs(output_dir, exist_ok=True)
        self.download_btn.config(state="disabled")
        self.progress_var.set(0.0)
        self.status_var.set("Starting download...")

        worker = threading.Thread(target=self._run_download, args=(url, output_dir), daemon=True)
        worker.start()

    def _run_download(self, url: str, output_dir: str):
        try:
            opts = self._build_ydl_opts(output_dir)
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            self.root.after(0, self._on_success)
        except Exception as exc:
            err_msg = strip_ansi(str(exc))
            self.root.after(0, lambda msg=err_msg: self._on_error(msg))

    def _on_success(self):
        self.download_btn.config(state="normal")
        self.progress_var.set(100.0)
        self.status_var.set("Download complete!")
        messagebox.showinfo("Success", "Download finished successfully.")

    def _on_error(self, error_message: str):
        self.download_btn.config(state="normal")
        self.status_var.set("Download failed.")
        messagebox.showerror("Download Error", f"Could not complete download:\n{error_message}")


if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.mainloop()