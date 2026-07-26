import yt_dlp

from backend.yt_common import base_opts


class PlaylistExtractor:

    def __init__(self):
        pass

    @staticmethod
    def extract_element(playlist_url):
        ydl_opts = {
            **base_opts(),
            "extract_flat": "in_playlist",
        }

        items = []
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            data = ydl.extract_info(playlist_url, download=False)

            playlist_name = data.get("title") or "playlist"

            for entry in data.get("entries") or []:
                if entry is None:
                    continue
                items.append({
                    "id": entry.get("id"),
                    "title": entry.get("title"),
                    "url": entry.get("url"),
                })

        return playlist_name, items

    @staticmethod
    def extract_single(track_url):
        """Retourne (titre, [item]) pour une seule musique/video."""
        ydl_opts = {
            **base_opts(),
            "skip_download": True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            data = ydl.extract_info(track_url, download=False)

        title = data.get("title") or "musique"
        item = {
            "id": data.get("id"),
            "title": title,
            "url": data.get("webpage_url") or track_url,
        }
        return title, [item]