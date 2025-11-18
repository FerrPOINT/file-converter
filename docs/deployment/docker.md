# 🐳 Docker Deployment

Полное руководство по развертыванию File Converter с использованием Docker и Docker Compose.

## 📋 Предварительные требования

- **Docker** 20.10+
- **Docker Compose** 2.0+
- **4GB RAM** минимум
- **10GB** свободного места на диске

## 🚀 Быстрый старт

### 1. Клонирование и сборка

```bash
# Клонирование репозитория
git clone <repository-url>
cd file-converter

# Сборка образа
docker build -t file-converter .
```

### 2. Запуск контейнера

```bash
# Запуск с портами
docker run --rm -p 8000:8000 -p 8501:8501 file-converter
```

### 3. Проверка работы

```bash
# Health check
curl http://localhost:8000/health

# Проверка логов
docker logs <container-id>
```

## 🔧 Docker Compose

### Базовая конфигурация

```yaml
# docker-compose.yml
version: '3.8'

services:
  file-converter:
    build: .
    ports:
      - "8000:8000"
      - "8501:8501"
    environment:
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - STREAMLIT_PORT=8501
      - TESSERACT_LANG=rus+eng
      - OCR_TIMEOUT=30
      - MAX_OCR_PAGES=200
    volumes:
      - ./uploads:/app/uploads
      - ./converted:/app/converted
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### Запуск с Docker Compose

```bash
# Запуск в фоне
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

## 🏗️ Production конфигурация

### Расширенная конфигурация

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  file-converter:
    build: 
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
      - "8501:8501"
    environment:
      # Основные настройки
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - STREAMLIT_PORT=8501
      
      # OCR настройки
      - TESSERACT_LANG=rus+eng
      - OCR_TIMEOUT=60
      - MAX_OCR_PAGES=500
      
      # Производительность
      - MAX_FILE_SIZE=200MB
      - CONVERSION_TIMEOUT=600
      - MAX_WORKERS=10
      
      # Логирование
      - LOG_LEVEL=INFO
      - LOG_FORMAT=json
      
      # Безопасность
      - CORS_ORIGINS=https://yourdomain.com
      - API_KEY_REQUIRED=true
    volumes:
      - file-converter-uploads:/app/uploads
      - file-converter-converted:/app/converted
      - file-converter-logs:/app/logs
      - file-converter-cache:/app/cache
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2.0'
        reservations:
          memory: 2G
          cpus: '1.0'
    networks:
      - file-converter-network

  # Nginx reverse proxy
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - file-converter
    restart: unless-stopped
    networks:
      - file-converter-network

  # Redis для кэширования
  redis:
    image: redis:7-alpine
    volumes:
      - redis-data:/data
    restart: unless-stopped
    networks:
      - file-converter-network

volumes:
  file-converter-uploads:
  file-converter-converted:
  file-converter-logs:
  file-converter-cache:
  redis-data:

networks:
  file-converter-network:
    driver: bridge
```

### Nginx конфигурация

```nginx
# nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream file-converter {
        server file-converter:8000;
    }
    
    upstream streamlit {
        server file-converter:8501;
    }
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=upload:10m rate=2r/s;
    
    server {
        listen 80;
        server_name yourdomain.com;
        
        # Redirect to HTTPS
        return 301 https://$server_name$request_uri;
    }
    
    server {
        listen 443 ssl http2;
        server_name yourdomain.com;
        
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        
        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        
        # API endpoints
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            
            proxy_pass http://file-converter;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # Timeouts
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 300s;
            
            # File upload limits
            client_max_body_size 200M;
        }
        
        # Streamlit UI
        location / {
            limit_req zone=upload burst=10 nodelay;
            
            proxy_pass http://streamlit;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket support
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }
    }
}
```

## 🔧 Оптимизация Dockerfile

### Многоэтапная сборка

```dockerfile
# Dockerfile.optimized
# Этап 1: Сборка зависимостей
FROM python:3.9-slim as builder

WORKDIR /app

# Установка системных зависимостей для сборки
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libmagic1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgthread-2.0-0 \
    libffi-dev \
    shared-mime-info \
    libgl1-mesa-dev \
    libgl1-mesa-dri \
    libx11-6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Копирование requirements
COPY requirements.txt .

# Установка Python зависимостей
RUN pip install --no-cache-dir --user -r requirements.txt

# Этап 2: Финальный образ
FROM python:3.9-slim

WORKDIR /app

# Установка только runtime зависимостей
RUN apt-get update && apt-get install -y \
    libmagic1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libgomp1 \
    libgthread-2.0-0 \
    libffi6 \
    shared-mime-info \
    libgl1-mesa-dri \
    libx11-6 \
    # Pandoc и LaTeX
    pandoc \
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    # OCR зависимости
    tesseract-ocr \
    tesseract-ocr-rus \
    tesseract-ocr-eng \
    # Дополнительные инструменты
    antiword \
    unrtf \
    poppler-utils \
    catdoc \
    # Обработка изображений
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libfreetype6-dev \
    && rm -rf /var/lib/apt/lists/*

# Копирование Python зависимостей из builder
COPY --from=builder /root/.local /root/.local

# Копирование приложения
COPY . .

# Создание пользователя
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Переменные окружения
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONPATH=/app
ENV TESSDATA_PREFIX=/usr/share/tesseract-ocr/5/tessdata

# Создание директорий
RUN mkdir -p /app/uploads /app/converted /app/logs /app/cache

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Экспорт портов
EXPOSE 8000 8501

# Запуск
CMD ["./start.sh"]
```

## 📊 Мониторинг

### Docker Compose с мониторингом

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  file-converter:
    build: .
    ports:
      - "8000:8000"
      - "8501:8501"
    environment:
      - LOG_LEVEL=INFO
      - METRICS_ENABLED=true
    volumes:
      - ./uploads:/app/uploads
      - ./converted:/app/converted
      - ./logs:/app/logs
    restart: unless-stopped
    networks:
      - monitoring

  # Prometheus для метрик
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
    networks:
      - monitoring

  # Grafana для дашбордов
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    volumes:
      - grafana-data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./grafana/datasources:/etc/grafana/provisioning/datasources
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    networks:
      - monitoring

  # Log aggregation
  loki:
    image: grafana/loki
    ports:
      - "3100:3100"
    volumes:
      - loki-data:/loki
    command: -config.file=/etc/loki/local-config.yaml
    networks:
      - monitoring

  # Log collection
  promtail:
    image: grafana/promtail
    volumes:
      - ./logs:/var/log/app
      - ./promtail.yml:/etc/promtail/config.yml
    command: -config.file=/etc/promtail/config.yml
    networks:
      - monitoring

volumes:
  prometheus-data:
  grafana-data:
  loki-data:

networks:
  monitoring:
    driver: bridge
```

## 🔒 Безопасность

### Безопасная конфигурация

```yaml
# docker-compose.secure.yml
version: '3.8'

services:
  file-converter:
    build: .
    ports:
      - "127.0.0.1:8000:8000"
      - "127.0.0.1:8501:8501"
    environment:
      - API_KEY_REQUIRED=true
      - CORS_ORIGINS=https://yourdomain.com
      - MAX_FILE_SIZE=50MB
      - RATE_LIMIT=10
    volumes:
      - file-converter-uploads:/app/uploads:ro
      - file-converter-converted:/app/converted:ro
    restart: unless-stopped
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp
      - /app/cache
    cap_drop:
      - ALL
    cap_add:
      - CHOWN
      - SETGID
      - SETUID
    networks:
      - secure-network

  # Traefik reverse proxy
  traefik:
    image: traefik:v2.10
    command:
      - --api.dashboard=true
      - --providers.docker=true
      - --providers.docker.exposedbydefault=false
      - --entrypoints.web.address=:80
      - --entrypoints.websecure.address=:443
      - --certificatesresolvers.letsencrypt.acme.tlschallenge=true
      - --certificatesresolvers.letsencrypt.acme.email=admin@yourdomain.com
      - --certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - letsencrypt:/letsencrypt
    networks:
      - secure-network

volumes:
  file-converter-uploads:
  file-converter-converted:
  letsencrypt:

networks:
  secure-network:
    driver: bridge
```

## 🚀 CI/CD

### GitHub Actions

```yaml
# .github/workflows/docker.yml
name: Docker Build and Deploy

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    
    - name: Build Docker image
      uses: docker/build-push-action@v4
      with:
        context: .
        push: false
        tags: file-converter:latest
        cache-from: type=gha
        cache-to: type=gha,mode=max
    
    - name: Test Docker image
      run: |
        docker run --rm -d -p 8000:8000 -p 8501:8501 --name test-container file-converter:latest
        sleep 30
        curl -f http://localhost:8000/health
        docker stop test-container

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to production
      run: |
        # Deploy to your production server
        echo "Deploying to production..."
```

## 📋 Troubleshooting

### Частые проблемы

#### 1. Контейнер не запускается
```bash
# Проверка логов
docker logs <container-id>

# Проверка ресурсов
docker stats <container-id>

# Проверка портов
docker port <container-id>
```

#### 2. OCR не работает
```bash
# Проверка Tesseract в контейнере
docker exec -it <container-id> tesseract --version
docker exec -it <container-id> tesseract --list-langs

# Проверка языковых пакетов
docker exec -it <container-id> ls -la /usr/share/tesseract-ocr/5/tessdata/
```

#### 3. Медленная работа
```bash
# Увеличение ресурсов
docker run --rm -m 4g -c 2 -p 8000:8000 -p 8501:8501 file-converter

# Оптимизация OCR
docker run --rm -e MAX_OCR_PAGES=50 -p 8000:8000 -p 8501:8501 file-converter
```

### Полезные команды

```bash
# Просмотр всех контейнеров
docker ps -a

# Очистка неиспользуемых образов
docker image prune -a

# Очистка volumes
docker volume prune

# Мониторинг ресурсов
docker stats

# Вход в контейнер
docker exec -it <container-id> /bin/bash
```

---

**Docker deployment** обеспечивает простое и надежное развертывание File Converter в любой среде с поддержкой масштабирования и мониторинга.

