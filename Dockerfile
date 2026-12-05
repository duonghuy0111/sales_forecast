FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONNUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \ 
    build-essential default-libmysqlclient-dev default-mysql-client pkg-config \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements/ requirements/
RUN pip install -r requirements/dev.txt 
COPY . .