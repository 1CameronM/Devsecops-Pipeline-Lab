FROM python:3.13-slim
# Fixed: install the latest OS security patches
RUN apt-get update && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends iputils-ping \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
# Fixed: remove pip after installing, the app doesn't need it to run
RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip
COPY app.py .
# Fixed: run as a non-root user
RUN useradd --create-home appuser
USER appuser
CMD ["python", "app.py"]
