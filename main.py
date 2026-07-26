import os
import sys

from streamlit.web import cli as stcli

# Point d'entree unique : lance l'app Streamlit.
# Le port est pris depuis $PORT (Cloud Run, Railway, Render...) sinon 8501.
APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "app.py")


def main():
    port = os.environ.get("PORT", "8501")
    sys.argv = [
        "streamlit",
        "run",
        APP,
        "--server.port", port,
        "--server.address", "0.0.0.0",
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
    ]
    sys.exit(stcli.main())


if __name__ == "__main__":
    main()