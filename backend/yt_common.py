import os
import tempfile

# Options yt-dlp communes a l'extraction et au telechargement.
# Objectif : contourner le blocage anti-bot de YouTube quand l'app tourne
# depuis une IP de datacenter (Render, Railway, Cloud Run...).
#
# Variables d'environnement supportees :
#   YTDLP_COOKIEFILE       chemin vers un fichier cookies.txt (format Netscape)
#   YTDLP_COOKIES_CONTENT  contenu brut d'un cookies.txt (ecrit dans un fichier temporaire)
#   YTDLP_PROXY            proxy a utiliser, ex: http://user:pass@host:port


def _resolve_cookiefile():
    path = os.environ.get("YTDLP_COOKIEFILE")
    if path and os.path.exists(path):
        return path

    content = os.environ.get("YTDLP_COOKIES_CONTENT")
    if content:
        tmp = os.path.join(tempfile.gettempdir(), "yt_cookies.txt")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(content)
        return tmp

    return None


def base_opts():
    """Options de base a fusionner dans chaque appel yt-dlp."""
    opts = {
        "quiet": True,
        # Clients moins souvent challenges par l'anti-bot (tentative gratuite).
        "extractor_args": {
            "youtube": {"player_client": ["default", "web_safari", "mweb", "tv"]}
        },
    }

    cookiefile = _resolve_cookiefile()
    if cookiefile:
        opts["cookiefile"] = cookiefile

    proxy = os.environ.get("YTDLP_PROXY")
    if proxy:
        opts["proxy"] = proxy

    return opts