# INTERESTING-PROJECTS-FOR-BEGINNERS
THESE ARE BEGGINER PROJECTS FOR STUDENTS WHO HAVE STARTED CODING EARLY
# YouTube Downloader GUI (`yt-dlp` + `tkinter`)

A lightweight desktop GUI application built with Python, `tkinter`, `yt-dlp`, and `imageio-ffmpeg` for downloading YouTube videos as **MP4** or extracting audio as **MP3**.

## Features

* **Video & Audio Modes:** Download merged **MP4** video or extract **192 kbps MP3** audio.
* **Custom Save Location:** Choose any destination folder (defaults to your `Downloads` directory).
* **Live Progress & Status:** Displays real-time download percentage, speed, ETA, and merging/post-processing status.
* **Responsive UI:** Runs downloads in a background thread so the interface stays responsive.
* **Bundled FFmpeg Support:** Uses `imageio-ffmpeg` to handle stream merging and audio conversion without relying on system `PATH` configuration.

## Prerequisites

* **Python 3.9+** (with `tkinter` included, which comes standard with most Python installers)
* Dependencies:
  * `yt-dlp`
  * `imageio-ffmpeg`

## Installation

1. Clone the repository and navigate into the project folder:

   ```bash
   git clone <your-repo-url>
   cd <your-repo-folder>
   ```

2. Install the required Python packages:

   ```bash
   pip install -U yt-dlp imageio-ffmpeg
   ```

## Usage

Run the application:

```bash
python yt_downloader_gui.py
```

1. Paste a YouTube video URL into the **YouTube URL** field.
2. Select or browse for your target save folder under **Save To**.
3. Choose **Video (MP4)** or **Audio Only (MP3)** from the **Format** dropdown.
4. Click **Download** and wait for the completion prompt.

## Notes & Troubleshooting

* **Single Video Behavior:** Playlist URLs are set to single-video mode (`noplaylist: True`) by default.
* **Frequent `yt-dlp` Updates:** YouTube frequently updates its streaming formats; if downloads fail unexpectedly, update `yt-dlp` with `pip install -U yt-dlp`.
* **Responsible Use:** Only download content that you have permission to download or that is permitted for offline use under applicable terms and copyright laws.

## License

Add your preferred license (for example, MIT) here
