# Ayllu Counsel — Hugging Face Space. Stdlib HTTP. No Gradio.
# Explicit COPY: the org deployer forbids bare COPY .
FROM mirror.gcr.io/library/python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=7860
COPY allodial.py ./allodial.py
COPY app.py ./app.py
COPY index.html ./index.html
COPY szl-space-hologram.css ./szl-space-hologram.css
COPY szl-space-hologram.js ./szl-space-hologram.js
EXPOSE 7860
CMD ["python", "-u", "app.py"]
