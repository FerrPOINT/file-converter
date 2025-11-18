# 🚀 Быстрый старт

Это руководство поможет вам быстро запустить File Converter и начать конвертировать документы.

## 📋 Предварительные требования

- **Docker** (рекомендуется) или **Python 3.9+**
- **Git** для клонирования репозитория
- **4GB RAM** минимум для OCR обработки

## 🐳 Запуск через Docker (Рекомендуется)

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd file-converter
```

### 2. Сборка и запуск
```bash
# Сборка образа
docker build -t file-converter .

# Запуск контейнера
docker run --rm -p 8000:8000 -p 8501:8501 file-converter
```

### 3. Проверка работы
Откройте браузер и перейдите по адресам:
- **Web UI**: http://localhost:8501
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🐍 Локальная установка

### 1. Установка зависимостей
```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Установка системных зависимостей

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-rus \
    tesseract-ocr-eng \
    pandoc \
    texlive-latex-base
```

#### macOS
```bash
brew install tesseract tesseract-lang pandoc
```

#### Windows
```bash
# Установите Tesseract OCR с официального сайта
# https://github.com/UB-Mannheim/tesseract/wiki
# Добавьте в PATH: C:\Program Files\Tesseract-OCR

# Установите Pandoc
# https://pandoc.org/installing.html
```

### 3. Запуск приложения
```bash
python run.py
```

## 🎯 Первые шаги

### 1. Загрузка файла через Web UI
1. Откройте http://localhost:8501
2. Нажмите "Browse files" или перетащите файл
3. Выберите документ (PDF, DOCX, XLSX и т.д.)
4. Нажмите "Convert to Markdown"
5. Скачайте результат

### 2. Использование API
```python
import requests

# Загрузка файла
with open('document.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/api/v1/upload', files=files)
    file_id = response.json()['file_id']

# Конвертация
response = requests.post('http://localhost:8000/api/v1/convert', 
                        json={'file_id': file_id})
markdown_file_id = response.json()['markdown_file_id']

# Скачивание результата
response = requests.get(f'http://localhost:8000/api/v1/download/{markdown_file_id}')
markdown_content = response.text

print(markdown_content)
```

### 3. Тестирование с примером
```bash
# Создание тестового файла
echo "Привет, мир! Это тестовый документ." > test.txt

# Конвертация через API
curl -X POST -F "file=@test.txt" http://localhost:8000/api/v1/upload
```

## 📊 Поддерживаемые форматы

| Формат | Расширение | Особенности |
|--------|------------|-------------|
| PDF | `.pdf` | OCR, таблицы, изображения |
| Word | `.docx` | Полная структура |
| Excel | `.xlsx` | Многолистовые файлы |
| PowerPoint | `.pptx` | Слайды и заметки |
| Текст | `.txt` | Простой текст |
| CSV | `.csv` | Табличные данные |
| HTML | `.html` | Веб-контент |
| RTF | `.rtf` | Rich Text Format |
| ODT | `.odt` | OpenDocument Text |
| EPUB | `.epub` | Электронные книги |
| LaTeX | `.tex` | Научные документы |
| XML | `.xml` | Структурированные данные |

## 🔧 Основные настройки

### Переменные окружения
```bash
# Основные настройки
export API_HOST=0.0.0.0
export API_PORT=8000
export STREAMLIT_PORT=8501

# OCR настройки
export TESSERACT_LANG=rus+eng
export OCR_TIMEOUT=30
export MAX_OCR_PAGES=200

# Производительность
export MAX_FILE_SIZE=100MB
export CONVERSION_TIMEOUT=300
```

### Конфигурация Docker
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
      - TESSERACT_LANG=rus+eng
      - OCR_TIMEOUT=30
    volumes:
      - ./uploads:/app/uploads
      - ./converted:/app/converted
```

## 🧪 Тестирование

### Запуск тестов
```bash
# Тестирование всех форматов
python test_all_formats.py

# Тестирование Excel
python test_excel_formats.py

# Тестирование OCR
python test_ocr_functionality.py
```

### Проверка здоровья системы
```bash
# Health check
curl http://localhost:8000/health

# Ожидаемый ответ
{
  "status": "healthy",
  "timestamp": "2025-01-15T15:30:00Z",
  "version": "1.0.0"
}
```

## 🐛 Устранение неполадок

### Проблемы с Docker
```bash
# Проверка логов
docker logs <container-id>

# Пересборка образа
docker build --no-cache -t file-converter .
```

### Проблемы с OCR
```bash
# Проверка Tesseract
tesseract --version
tesseract --list-langs

# Должны быть доступны: eng, rus
```

### Проблемы с производительностью
- Увеличьте `OCR_TIMEOUT` для больших файлов
- Уменьшите `MAX_OCR_PAGES` для быстрой обработки
- Используйте SSD для временных файлов

## 📚 Следующие шаги

1. **Изучите API**: [API Документация](api/rest-api.md)
2. **Настройте конфигурацию**: [Конфигурация](configuration.md)
3. **Изучите архитектуру**: [Архитектура](architecture/overview.md)
4. **Примеры интеграции**: [Примеры](examples/)

## 🆘 Получение помощи

- **GitHub Issues**: Для багов и feature requests
- **GitHub Discussions**: Для вопросов
- **Документация**: Всегда актуальная в этом репозитории

---

**Готово!** Теперь вы можете конвертировать документы в Markdown с поддержкой русского языка и OCR.

