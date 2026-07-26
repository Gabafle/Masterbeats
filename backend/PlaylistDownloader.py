import os
import shutil
import sys
import zipfile

import yt_dlp
from yt_dlp.utils import sanitize_filename

from backend.yt_common import base_opts

SUPPORTED_FORMATS = ("mp3", "mp4")


class PlaylistDownloader:


    @staticmethod
    def _build_opts(file_format, common_opts):
        if file_format == "mp3":
            return {
                **common_opts,
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            }
        return {
            **common_opts,
            "format": "bestvideo+bestaudio/best",
            "merge_output_format": "mp4",
        }

    @staticmethod
    def download_playlist(playlist_name, items, file_format="mp3",
                          output_dir="./data/output/rawdata", progress_callback=None):
        file_format = file_format.lower()
        if file_format not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Format non supporte: '{file_format}' (attendus : {', '.join(SUPPORTED_FORMATS)})"
            )

        os.makedirs(output_dir, exist_ok=True)

        dl_opts = {
            **base_opts(),
            "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
            "ignoreerrors": True,
        }

        opts = PlaylistDownloader._build_opts(file_format, dl_opts)

        # 1) telechargement de chaque morceau dans le format demande
        filepaths = []
        total = len(items)
        with yt_dlp.YoutubeDL(opts) as ydl:
            for index, item in enumerate(items, start=1):
                info = ydl.extract_info(item["url"], download=True)
                if info is not None:  # None = video indisponible
                    for dl in info.get("requested_downloads") or []:
                        filepaths.append(dl.get("filepath"))
                if progress_callback:
                    progress_callback(index, total)


        zip_dir = os.path.dirname(output_dir) or "."  # ./data/output
        os.makedirs(zip_dir, exist_ok=True)
        zip_name = os.path.join(
            zip_dir, f"{sanitize_filename(playlist_name)}_{file_format}.zip"
        )

        with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
            for path in filepaths:
                if path and os.path.exists(path):
                    zipf.write(path, arcname=os.path.basename(path))

        return zip_name
