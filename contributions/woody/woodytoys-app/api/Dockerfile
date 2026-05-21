FROM python:3.9-slim

WORKDIR /app

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Installer les dépendances Python
RUN pip install --no-cache-dir \
    flask==2.3.3 \
    flask-cors==4.0.0 \
    mysql-connector-python==8.1.0 \
    redis==5.0.1 \
    requests==2.31.0

COPY main.py .
COPY woody.py .

EXPOSE 5000

CMD ["python", "-u", "main.py"]
