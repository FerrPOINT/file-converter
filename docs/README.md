# 📚 Документация File Converter

Добро пожаловать в документацию File Converter - профессиональной системы конвертации документов в Markdown с поддержкой OCR и русского языка.

## 📖 Содержание

### 🚀 [Быстрый старт](quick-start.md)
- Установка и запуск
- Первые шаги
- Примеры использования

### 🏗️ [Архитектура](architecture/)
- [Обзор системы](architecture/overview.md)
- [Iron Technologies](architecture/iron-technologies.md)
- [OCR система](architecture/ocr-system.md)
- [API архитектура](architecture/api-architecture.md)

### 🔧 [API Документация](api/)
- [REST API](api/rest-api.md)
- [Endpoints](api/endpoints.md)
- [Модели данных](api/data-models.md)
- [Коды ошибок](api/error-codes.md)

### 📝 [Примеры использования](examples/)
- [Python SDK](examples/python-sdk.md)
- [JavaScript/Node.js](examples/javascript.md)
- [cURL примеры](examples/curl.md)
- [Интеграция с другими системами](examples/integrations.md)

### 🚀 [Развертывание](deployment/)
- [Docker](deployment/docker.md)
- [Локальная установка](deployment/local.md)
- [Production](deployment/production.md)
- [Мониторинг](deployment/monitoring.md)

### 🔧 [Конфигурация](configuration.md)
- Переменные окружения
- Настройки OCR
- Оптимизация производительности

### 🧪 [Тестирование](testing.md)
- Unit тесты
- Integration тесты
- E2E тесты
- Тестовые данные

### 🐛 [Устранение неполадок](troubleshooting.md)
- Частые проблемы
- Логи и диагностика
- Производительность

### 📊 [Производительность](performance.md)
- Бенчмарки
- Оптимизации
- Масштабирование

## 🎯 Основные возможности

### Iron Technologies
File Converter использует специализированные библиотеки для каждого формата:

- **PDF**: `pdfplumber` с OCR через Tesseract
- **DOCX**: `python-docx` для полного извлечения контента
- **Excel**: `pandas` + `openpyxl` для табличных данных
- **PowerPoint**: `python-pptx` для презентаций
- **HTML**: `BeautifulSoup` для веб-контента
- **Универсальные**: `Pandoc` для сложных форматов

### OCR и распознавание
- **Tesseract OCR** с поддержкой русского языка
- **Умное определение языка** для смешанных документов
- **Предобработка изображений** для улучшения качества
- **Оптимизация производительности** с таймаутами и лимитами

### Поддерживаемые форматы
- PDF, DOCX, XLSX, PPTX, TXT, CSV, HTML
- RTF, ODT, EPUB, LaTeX, XML
- Все форматы с полной поддержкой русского языка

## 🚀 Быстрый старт

### Docker (Рекомендуется)
```bash
docker run --rm -p 8000:8000 -p 8501:8501 file-converter
```

### Локальная установка
```bash
pip install -r requirements.txt
python run.py
```

### Доступ к интерфейсам
- **Web UI**: http://localhost:8501
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📞 Поддержка

- **GitHub Issues**: Для багов и feature requests
- **GitHub Discussions**: Для вопросов и обсуждений
- **Документация**: Всегда актуальная в этом репозитории

---

**File Converter** - профессиональное решение для конвертации документов с поддержкой русского языка и OCR технологий.

