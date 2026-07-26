import base64
import os
import sys

import streamlit as st

# --- rendre le package backend importable (app lancee depuis la racine ou frontend/) ---
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.PlaylistExctractor import PlaylistExtractor
from backend.PlaylistDownloader import PlaylistDownloader

# ------------------------------------------------------------------ palette
NOIR = "#000000"
BLEU = "#233D4D"
ORANGE = "#FE7F2D"
GRIS = "#EAECF0"

# ------------------------------------------------------------------ styles
st.markdown(
    f"""
    <style>
    /* Soft background : base blanche + blobs de degrade flous animes (palette de l'app) */
    .stApp {{ background-color: #FFFFFF; overflow-x: hidden; }}
    .stApp::before {{
        content: "";
        position: fixed;
        inset: -20%;
        z-index: 0;
        pointer-events: none;
        background:
            radial-gradient(40% 40% at 15% 20%, rgba(35, 61, 77, .55), transparent 70%),
            radial-gradient(45% 45% at 85% 15%, rgba(254, 127, 45, .50), transparent 70%),
            radial-gradient(50% 50% at 75% 80%, rgba(35, 61, 77, .48), transparent 70%),
            radial-gradient(40% 40% at 25% 85%, rgba(254, 127, 45, .42), transparent 70%),
            radial-gradient(50% 50% at 50% 50%, rgba(234, 236, 240, .4), transparent 70%);
        filter: blur(70px);
        animation: mb-float 22s ease-in-out infinite alternate;
    }}
    @keyframes mb-float {{
        0%   {{ transform: translate3d(0, 0, 0) scale(1) rotate(0deg); }}
        50%  {{ transform: translate3d(2%, -3%, 0) scale(1.1) rotate(4deg); }}
        100% {{ transform: translate3d(-2%, 2%, 0) scale(1.05) rotate(-3deg); }}
    }}
    /* Le contenu reste au-dessus du background */
    .block-container {{ position: relative; z-index: 1; }}

    /* Masque la barre Streamlit (bouton Deploy + menu ⋮) */
    [data-testid="stHeader"] {{ display: none; }}
    [data-testid="stToolbar"] {{ display: none; }}
    #MainMenu {{ visibility: hidden; }}

    /* Retire le padding par defaut de Streamlit (haut + cotes) */
    .block-container,
    [data-testid="stMainBlockContainer"] {{
        padding-top: 92px;
        padding-left: 1rem;
        padding-right: 1rem;
    }}

    /* Hero — plein ecran, deux colonnes (texte + image) */
    .mb-hero {{
        position: relative;
        min-height: calc(100vh - 92px);
        padding: 48px 40px 96px;
        display: flex;
        flex-direction: row;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 64px;
    }}
    .mb-hero-text {{ max-width: 520px; text-align: left; }}
    .mb-hero h1 {{ font-size: 3.6rem; margin: 0; font-weight: 800; color: {BLEU}; line-height: 1.08; }}
    .mb-hero h1 span {{ color: {ORANGE}; }}
    .mb-hero p {{ font-size: 1.2rem; margin: 18px 0 0; color: #4a5b66; }}
    .mb-hero-img {{
        width: auto;
        max-width: 320px;
        max-height: 74vh;
        border-radius: 24px;
        border: 3px solid rgba(254, 127, 45, .35);
        box-shadow: 0 26px 60px rgba(254, 127, 45, .30),
                    0 10px 28px rgba(35, 61, 77, .18);
        animation: mb-hero-float 6s ease-in-out infinite;
    }}
    @keyframes mb-hero-float {{
        0%, 100% {{ transform: translateY(0) rotate(-1.2deg); }}
        50%      {{ transform: translateY(-14px) rotate(1.2deg); }}
    }}
    .mb-scroll-hint {{
        position: absolute;
        bottom: 28px;
        left: 50%;
        transform: translateX(-50%);
        font-size: 2.2rem;
        line-height: 1;
        color: {ORANGE};
        animation: mb-bounce 1.8s ease-in-out infinite;
    }}
    @keyframes mb-bounce {{
        0%, 100% {{ transform: translateX(-50%) translateY(0); opacity: .6; }}
        50%      {{ transform: translateX(-50%) translateY(10px); opacity: 1; }}
    }}

    /* Titre de section centre (accueil) */
    .mb-section--center {{ text-align: center; }}

    /* Apparition au scroll (cartes + bouton Commencer) */
    @keyframes mb-appear {{
        from {{ opacity: 0; transform: translateY(55px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}
    @supports (animation-timeline: view()) {{
        .mb-reveal,
        .st-key-start {{
            animation: mb-appear linear both;
            animation-timeline: view();
            animation-range: entry 0% cover 32%;
        }}
    }}

   
    /* Boutons principaux en orange */
    .stButton > button[kind="primary"],
    div[data-testid="stDownloadButton"] > button {{
        background-color: {ORANGE};
        border: none;
        color: white;
        font-weight: 700;
        border-radius: 10px;
        padding: .6rem 1.4rem;
    }}
    .stButton > button[kind="primary"]:hover,
    div[data-testid="stDownloadButton"] > button:hover {{
        background-color: #e56f1f;
        color: white;
    }}

    /* Titre de section */
    .mb-section {{ color: {BLEU}; font-weight: 800; font-size: 1.6rem; margin: 6px 0 18px; }}

    /* Carte blanche — contenu de la page extraction */
    .st-key-extract_card {{
        background: #FFFFFF;
        border: 1px solid #e6e8ee;
        border-radius: 18px;
        padding: 32px 36px;
        max-width: 820px;
        margin: 8px auto 0;
        box-shadow: 0 12px 34px rgba(35, 61, 77, .12);
    }}

    /* Header global — barre bleue fixee au viewport (pleine largeur, aucun espace) */
    .mb-header {{
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 1000;
        display: flex;
        align-items: center;
        background-color: {BLEU};
        padding: 12px 30px;
        box-sizing: border-box;
        min-height: 76px;
    }}
    .mb-header img {{
        height: 52px;
        width: auto;
        border-radius: 8px;
        margin-right: 12px;
    }}
    .mb-header .mb-header-title {{
        color: {ORANGE};
        font-size: 1.8rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: .5px;
    }}

    /* Bouton Accueil — pose en absolu par-dessus la barre, a droite */
    .st-key-home_btn {{
        position: fixed;
        top: 18px;
        right: 24px;
        width: auto !important;
        z-index: 1001;
    }}
    .st-key-home_btn button {{
        background-color: {ORANGE};
        color: white;
        border: none;
        font-weight: 700;
        border-radius: 10px;
    }}
    .st-key-home_btn button:hover {{
        background-color: #e56f1f;
        color: white;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------ header global
@st.cache_data
def _asset_data_uri(filename):
    """Encode une image de data/assets en data URI (mis en cache)."""
    path = os.path.join(ROOT, "data", "assets", filename)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/jpeg;base64,{b64}"


st.set_page_config(page_title="MasterBeats", page_icon=f"{_asset_data_uri('logo.jpg')}", layout="wide")


def render_header(show_home=False):
    st.markdown(
        f"""
        <div class="mb-header">
            <img src="{_asset_data_uri('logo.jpg')}" alt="MasterBeats" />
            <p class="mb-header-title">MasterBeats</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if show_home:
        if st.button("← Accueil", key="home_btn"):
            go("home")


# ------------------------------------------------------------------ helpers
@st.cache_data(show_spinner="Lecture de la playlist…")
def load_playlist(url):
    """Retourne (playlist_name, items) — mis en cache par URL."""
    return PlaylistExtractor.extract_element(url)


@st.cache_data(show_spinner="Lecture de la musique…")
def load_single(url):
    """Retourne (titre, [item]) pour une seule musique — mis en cache par URL."""
    return PlaylistExtractor.extract_single(url)


def go(page):
    st.session_state.page = page
    st.rerun()


# navigation
if "page" not in st.session_state:
    st.session_state.page = "home"


# ================================================================== PAGE ACCUEIL
def render_home():
    st.markdown(
        f"""
        <div class="mb-hero">
            <div class="mb-hero-text">
                <h1>Master<span>Beats</span></h1>
                <p>Transforme n'importe quelle playlist YouTube en fichiers MP3 ou MP4, prêts à télécharger.</p>
            </div>
            <img class="mb-hero-img" src="{_asset_data_uri('logo_landing_page.jpg')}" alt="Cassette audio MasterBeats" />
            <div class="mb-scroll-hint">⌄</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    _, cbtn, _ = st.columns([2, 1, 2])
    with cbtn:
        if st.button("Commencer", type="primary", use_container_width=True, key="start"):
            go("extract")


def render_extract():
    with st.container(key="extract_card"):
        # --- type de contenu (toggle Musique / Playlist) ---
        mode = st.segmented_control(
            "Que veux-tu récupérer ?",
            options=["Musique", "Playlist"],
            default="Playlist",
            selection_mode="single",
        )
        mode = mode or "Playlist"
        is_single = mode == "Musique"

        titre_section = "Extraire une musique" if is_single else "Extraire une playlist"
        st.markdown(f'<div class="mb-section">{titre_section}</div>', unsafe_allow_html=True)

        # --- format (toggle MP3 / MP4) ---
        fmt = st.segmented_control(
            "Format", options=["MP3", "MP4"], default="MP3", selection_mode="single"
        )
        fmt = (fmt or "MP3").lower()

        # --- URL ---
        if is_single:
            url = st.text_input("URL de la musique YouTube", placeholder="https://www.youtube.com/watch?v=…")
            btn_label = "Prévisualiser la musique"
            warn_msg = "Colle d'abord une URL de musique."
            err_msg = "Impossible de lire la musique"
        else:
            url = st.text_input("URL de la playlist YouTube", placeholder="https://www.youtube.com/playlist?list=…")
            btn_label = "Prévisualiser la playlist"
            warn_msg = "Colle d'abord une URL de playlist."
            err_msg = "Impossible de lire la playlist"

        # --- previsualisation ---
        if st.button(btn_label):
            if not url.strip():
                st.warning(warn_msg)
            else:
                try:
                    loader = load_single if is_single else load_playlist
                    name, items = loader(url.strip())
                    st.session_state.preview = {"name": name, "items": items, "url": url.strip()}
                    st.session_state.pop("result", None)
                except Exception as e:
                    st.error(f"{err_msg} : {e}")

        preview = st.session_state.get("preview")
        if preview:
            n = len(preview["items"])
            libelle = f"{n} morceau" if n <= 1 else f"{n} morceaux"
            icone = "🎵" if is_single else "📋"
            st.markdown(f"#### {icone} {preview['name']}  ·  {libelle}")
            with st.container(height=260, border=True):
                for i, item in enumerate(preview["items"], start=1):
                    st.write(f"**{i}.** {item['title']}")

            # --- lancer l'extraction ---
            st.markdown(
                """
                <style>
                .st-key-extract_btn button p::before {
                    content: "";
                    display: inline-block;
                    width: 1.2em;
                    height: 1.2em;
                    margin-right: 0.5em;
                    vertical-align: -0.25em;
                    background-image: url("https://icones8.fr/icon/iKWyX7rF7yR2/wrench");
                    background-size: contain;
                    background-repeat: no-repeat;
                    background-position: center;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Lancer l'extraction ({fmt.upper()})", type="primary", key="extract_btn"):
                bar = st.progress(0.0, text="Préparation…")

                def on_progress(done, total):
                    bar.progress(done / total, text=f"Téléchargement {done}/{total}")

                try:
                    zip_path = PlaylistDownloader.download_playlist(
                        preview["name"], preview["items"], fmt, progress_callback=on_progress
                    )
                    bar.progress(1.0, text="Création du ZIP…")
                    with open(zip_path, "rb") as f:
                        data = f.read()
                    st.session_state.result = {
                        "zip_name": os.path.basename(zip_path),
                        "bytes": data,
                    }
                    st.markdown(
                        """
                        <style>
                        [data-testid="stToast"]::before {
                            content: "";
                            display: inline-block;
                            flex-shrink: 0;
                            width: 1.4em;
                            height: 1.4em;
                            margin-right: 0.5em;
                            vertical-align: -0.3em;
                            background-image: url("https://img.icons8.com/?size=100&id=GUvwBPDCXtHA&format=png&color=000000");
                            background-size: contain;
                            background-repeat: no-repeat;
                            background-position: center;
                        }
                        </style>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.toast("Extraction terminée")
                    st.balloons()
                except Exception as e:
                    st.error(f"Échec de l'extraction : {e}")

        # --- resultat / telechargement ---
        result = st.session_state.get("result")
        if result:
            st.success("Ta playlist est prête !")

            st.markdown(
                """
                <style>
                .st-key-download_button button p::before {
                    content: "";
                    display: inline-block;
                    width: 1.2em;
                    height: 1.2em;
                    margin-right: 0.5em;
                    vertical-align: -0.25em;
                    background-image: url("https://img.icons8.com/?size=100&id=pxSTPSxNix4C&format=png&color=000000");
                    background-size: contain;
                    background-repeat: no-repeat;
                    background-position: center;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            st.download_button(f"Télécharger le résultat", key="download_button", data=result["bytes"],
                               file_name=result["zip_name"],
                               mime="application/zip",
                               type="primary")


# ------------------------------------------------------------------ routeur
render_header(show_home=st.session_state.page != "home")

if st.session_state.page == "home":
    render_home()
else:
    render_extract()
