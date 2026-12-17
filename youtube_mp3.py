
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import yt_dlp
import threading
import os
import queue


class YouTubeMP3Downloader:

    def __init__(self, root):
        self.root = root
        self.root.title("YouTube MP3 Downloader")
        self.root.geometry("550x350")
        self.root.resizable(False, False)

        self.download_folder = os.path.expanduser("~/Downloads")
        self.messages = queue.Queue()

        self.create_interface()
        self.root.after(100, self.process_messages)

    def create_interface(self):

        title = tk.Label(
            self.root,
            text="YouTube MP3 Downloader",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=20)

        tk.Label(
            self.root,
            text="URL de la vidéo YouTube :",
            font=("Arial", 11)
        ).pack()

        self.url_entry = tk.Entry(
            self.root,
            width=60,
            font=("Arial", 10)
        )
        self.url_entry.pack(pady=10, ipady=5)

        self.folder_label = tk.Label(
            self.root,
            text=f"Dossier : {self.download_folder}",
            font=("Arial", 9)
        )
        self.folder_label.pack(pady=5)

        tk.Button(
            self.root,
            text="Choisir le dossier",
            command=self.choose_folder
        ).pack(pady=5)

        self.download_button = tk.Button(
            self.root,
            text="Télécharger en MP3",
            font=("Arial", 12, "bold"),
            bg="#28a745",
            fg="white",
            command=self.start_download
        )
        self.download_button.pack(pady=15, ipadx=15, ipady=5)

        self.progress = ttk.Progressbar(
            self.root,
            length=400,
            mode="determinate"
        )
        self.progress.pack(pady=5)

        self.status_label = tk.Label(
            self.root,
            text="En attente...",
            font=("Arial", 10)
        )
        self.status_label.pack(pady=10)

    def choose_folder(self):

        folder = filedialog.askdirectory()

        if folder:
            self.download_folder = folder
            self.folder_label.config(
                text=f"Dossier : {folder}"
            )

    def start_download(self):

        url = self.url_entry.get().strip()

        if not url:
            messagebox.showwarning(
                "Attention",
                "Veuillez entrer une URL YouTube."
            )
            return

        self.download_button.config(state="disabled")
        self.progress["value"] = 0
        self.status_label.config(text="Préparation...")

        thread = threading.Thread(
            target=self.download_audio,
            args=(url,),
            daemon=True
        )
        thread.start()

    def download_audio(self, url):

        def progress_hook(data):

            if data["status"] == "downloading":

                total = data.get("total_bytes") or data.get(
                    "total_bytes_estimate", 0
                )

                if total:
                    percent = data.get("downloaded_bytes", 0) / total * 100
                    self.messages.put(("progress", percent))

            elif data["status"] == "finished":
                self.messages.put(("status", "Conversion en MP3..."))

        options = {
            "format": "bestaudio/best",

            "outtmpl": os.path.join(
                self.download_folder,
                "%(title)s.%(ext)s"
            ),

            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],

            "progress_hooks": [progress_hook],

            "noplaylist": True,
            "quiet": True,
            "retries": 5,
            "fragment_retries": 5,
            "socket_timeout": 30,
        }

        try:
            with yt_dlp.YoutubeDL(options) as downloader:
                downloader.download([url])

            self.messages.put(("success", "Téléchargement terminé !"))

        except Exception as error:
            self.messages.put(("error", str(error)))

    def process_messages(self):

        try:
            while True:
                kind, value = self.messages.get_nowait()

                if kind == "progress":
                    self.progress["value"] = value
                    self.status_label.config(
                        text=f"Téléchargement : {value:.1f}%"
                    )

                elif kind == "status":
                    self.status_label.config(text=value)

                elif kind == "success":
                    self.progress["value"] = 100
                    self.status_label.config(text=value)
                    self.download_button.config(state="normal")

                    messagebox.showinfo(
                        "Succès",
                        f"Le fichier MP3 a été enregistré dans :\n"
                        f"{self.download_folder}"
                    )

                elif kind == "error":
                    self.status_label.config(text="Erreur de téléchargement")
                    self.download_button.config(state="normal")

                    messagebox.showerror("Erreur", value)

        except queue.Empty:
            pass

        self.root.after(100, self.process_messages)


if __name__ == "__main__":

    root = tk.Tk()
    app = YouTubeMP3Downloader(root)
    root.mainloop()
