FROM python:3.13-slim
# Fixed: install the latest OS security patches
RUN apt-get update && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends iputils-ping \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN pip install --no-cache-dir --upgrade pip
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
# Fixed: run as a non-root user
RUN useradd --create-home appuser
USER appuser
CMD ["python", "app.py"]
