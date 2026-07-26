FROM python:3.12-slim

# ffmpeg : indispensable pour la conversion mp3 et la fusion video/audio mp4
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# dependances python (installees en premier pour profiter du cache Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# code du projet
COPY . .

# Streamlit : port expose (surchargeable via $PORT pour Cloud Run / autres hotes)
ENV PORT=8501
EXPOSE 8501

# lancement de l'app web
CMD streamlit run frontend/app.py \
    --server.port=${PORT} \
    --server.address=0.0.0.0 \
    --server.headless=true \
    --browser.gatherUsageStats=false