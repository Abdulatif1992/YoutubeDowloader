import os
import sys
import threading
import re
import yt_dlp
import tkinter as tk
from tkinter import ttk, messagebox
import shutil

def extract_video_id(input_str: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", input_str):
        return input_str

    patterns = [
        r"youtu\.be/([A-Za-z0-9_-]{11})",
        r"[?&]v=([A-Za-z0-9_-]{11})",
        r"shorts/([A-Za-z0-9_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, input_str)
        if m:
            return m.group(1)
    raise ValueError("VIDEO_ID topilmadi. URL yoki ID noto‘g‘ri.")

def build_youtube_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"

def app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def sizeof_fmt(num, suffix="B"):
    for unit in ["", "Ki", "Mi", "Gi", "Ti"]:
        if abs(num) < 1024.0:
            return f"{num:3.1f}{unit}{suffix}"
        num /= 1024.0
    return f"{num:.1f}Pi{suffix}"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Downloader")
        self.geometry("620x200")
        self.resizable(False, False)

        self.url_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Tayyor.")

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="YouTube URL yoki VIDEO_ID:").grid(row=0, column=0, sticky="w")
        self.entry = ttk.Entry(frm, textvariable=self.url_var, width=70)
        self.entry.grid(row=1, column=0, columnspan=3, sticky="we", pady=(4, 10))
        self.entry.focus()

        self.progress = ttk.Progressbar(frm, mode="determinate")
        self.progress.grid(row=2, column=0, columnspan=3, sticky="we", pady=(0, 6))

        ttk.Label(frm, textvariable=self.status_var).grid(row=3, column=0, columnspan=3, sticky="w")

        self.btn = ttk.Button(frm, text="Download", command=self.on_download)
        self.btn.grid(row=4, column=0, sticky="w", pady=(10, 0))

        ttk.Button(frm, text="Exit", command=self.destroy).grid(row=4, column=2, sticky="e", pady=(10, 0))

        frm.columnconfigure(0, weight=1)

    def on_download(self):
        val = self.url_var.get().strip()
        if not val:
            messagebox.showwarning("Xato", "Iltimos URL yoki VIDEO_ID kiriting.")
            return

        self.btn.config(state="disabled")
        self.progress["value"] = 0
        self.status_var.set("Yuklanmoqda...")

        threading.Thread(target=self.worker, args=(val,), daemon=True).start()

    def progress_hook(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)

            if total:
                percent = downloaded / total * 100
                speed = d.get("speed") or 0

                text = (
                    f"{percent:5.1f}% of {sizeof_fmt(total)} "
                    f"at {sizeof_fmt(speed)}/s"
                )

                self.after(0, lambda: self.update_ui(percent, text))

        elif d["status"] == "finished":
            self.after(0, lambda: self.status_var.set("Birlashtirilmoqda (audio + video)..."))

    def update_ui(self, percent, text):
        self.progress["value"] = percent
        self.status_var.set(text)

    def worker(self, val: str):
        try:
            ffmpeg_path = shutil.which("ffmpeg")
            if not ffmpeg_path:
                raise RuntimeError("FFmpeg topilmadi. PATH ga qo‘shing yoki ffmpeg.exe ni exe yoniga qo‘ying.")

            video_id = extract_video_id(val)
            url = build_youtube_url(video_id)
            outtmpl = os.path.join(app_dir(), "%(title)s.%(ext)s")

            ydl_opts = {
                "format": "bestvideo+bestaudio/best",
                "outtmpl": outtmpl,
                "merge_output_format": "mkv",
                "noplaylist": True,
                "progress_hooks": [self.progress_hook],
                "quiet": False,
                "no_warnings": False,
                "verbose": True,

                # ENG MUHIMI: ffmpeg joylashuvini to'g'ri berish
                "ffmpeg_location": os.path.dirname(ffmpeg_path),
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            self.after(0, self.done_ok)

        except Exception as e:
            msg = str(e)
            self.after(0, lambda m=msg: self.done_err(m))


    def done_ok(self):
        self.progress["value"] = 100
        self.btn.config(state="normal")
        self.status_var.set("Tugadi. Video EXE joylashgan papkaga yuklandi.")
        messagebox.showinfo("OK", "Video muvaffaqiyatli yuklandi.")

    def done_err(self, msg):
        self.btn.config(state="normal")
        self.status_var.set("Xatolik yuz berdi.")
        messagebox.showerror("Xato", msg)

if __name__ == "__main__":
    App().mainloop()
