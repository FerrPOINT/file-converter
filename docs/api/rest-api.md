# 🔧 REST API Документация

File Converter предоставляет RESTful API для конвертации документов в Markdown. API построен на FastAPI и поддерживает все основные форматы документов.

## 🌐 Базовый URL

```
http://localhost:8000/api/v1
```

## 🔐 Аутентификация

В текущей версии API не требует аутентификации. В production рекомендуется добавить API ключи или JWT токены.

## 📋 Endpoints

### 1. Health Check

#### GET /health
Проверка состояния сервиса.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-15T15:30:00Z",
  "version": "1.0.0"
}
```

**Status Codes:**
- `200 OK` - Сервис работает нормально

---

### 2. Загрузка файла

#### POST /upload
Загрузка файла для конвертации.

**Request:**
- **Content-Type**: `multipart/form-data`
- **Body**: `file` (binary)

**Response:**
```json
{
  "file_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "document.pdf",
  "size": 1024000,
  "content_type": "application/pdf",
  "uploaded_at": "2025-01-15T15:30:00Z"
}
```

**Status Codes:**
- `200 OK` - Файл успешно загружен
- `400 Bad Request` - Неверный формат файла
- `413 Payload Too Large` - Файл слишком большой
- `415 Unsupported Media Type` - Неподдерживаемый тип файла

**Поддерживаемые форматы:**
- PDF (`.pdf`)
- Word (`.docx`)
- Excel (`.xlsx`)
- PowerPoint (`.pptx`)
- Текст (`.txt`)
- CSV (`.csv`)
- HTML (`.html`)
- RTF (`.rtf`)
- ODT (`.odt`)
- EPUB (`.epub`)
- LaTeX (`.tex`)
- XML (`.xml`)

---

### 3. Конвертация файла

#### POST /convert
Конвертация загруженного файла в Markdown.

**Request:**
```json
{
  "file_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response:**
```json
{
  "markdown_file_id": "660f9511-f30c-52e5-b827-557766551111",
  "file_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "conversion_time": 2.5,
  "pages_processed": 10,
  "ocr_pages": 3,
  "converted_at": "2025-01-15T15:30:02Z"
}
```

**Status Codes:**
- `200 OK` - Конвертация завершена успешно
- `202 Accepted` - Конвертация начата (асинхронная)
- `404 Not Found` - Файл не найден
- `422 Unprocessable Entity` - Ошибка конвертации
- `500 Internal Server Error` - Внутренняя ошибка сервера

---

### 4. Скачивание результата

#### GET /download/{markdown_file_id}
Скачивание конвертированного Markdown файла.

**Response:**
- **Content-Type**: `text/markdown; charset=utf-8`
- **Body**: Markdown контент

**Headers:**
```
Content-Type: text/markdown; charset=utf-8
Content-Disposition: attachment; filename="document.md"
Content-Length: 1024
```

**Status Codes:**
- `200 OK` - Файл успешно скачан
- `404 Not Found` - Файл не найден
- `410 Gone` - Файл удален (истек срок хранения)

---

## 📊 Модели данных

### FileInfo
```json
{
  "file_id": "string (UUID)",
  "filename": "string",
  "size": "integer",
  "content_type": "string",
  "uploaded_at": "string (ISO 8601)"
}
```

### ConversionResult
```json
{
  "markdown_file_id": "string (UUID)",
  "file_id": "string (UUID)",
  "status": "string (completed|processing|failed)",
  "conversion_time": "number",
  "pages_processed": "integer",
  "ocr_pages": "integer",
  "converted_at": "string (ISO 8601)"
}
```

### ErrorResponse
```json
{
  "error": "string",
  "message": "string",
  "details": "object",
  "timestamp": "string (ISO 8601)"
}
```

## 🔍 Коды ошибок

### HTTP Status Codes

| Код | Описание | Причина |
|-----|----------|---------|
| 200 | OK | Успешная операция |
| 202 | Accepted | Операция принята в обработку |
| 400 | Bad Request | Неверный запрос |
| 404 | Not Found | Ресурс не найден |
| 413 | Payload Too Large | Файл слишком большой |
| 415 | Unsupported Media Type | Неподдерживаемый тип файла |
| 422 | Unprocessable Entity | Ошибка обработки |
| 500 | Internal Server Error | Внутренняя ошибка сервера |

### Детальные коды ошибок

```json
{
  "error": "CONVERSION_FAILED",
  "message": "Не удалось конвертировать файл",
  "details": {
    "reason": "UNSUPPORTED_FORMAT",
    "file_type": "application/unknown",
    "suggested_action": "Проверьте формат файла"
  }
}
```

## 📝 Примеры использования

### Python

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

### JavaScript/Node.js

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

async function convertDocument(filePath) {
    // Загрузка файла
    const form = new FormData();
    form.append('file', fs.createReadStream(filePath));
    
    const uploadResponse = await axios.post('http://localhost:8000/api/v1/upload', form, {
        headers: form.getHeaders()
    });
    
    const fileId = uploadResponse.data.file_id;
    
    // Конвертация
    const convertResponse = await axios.post('http://localhost:8000/api/v1/convert', {
        file_id: fileId
    });
    
    const markdownFileId = convertResponse.data.markdown_file_id;
    
    // Скачивание результата
    const downloadResponse = await axios.get(`http://localhost:8000/api/v1/download/${markdownFileId}`);
    
    return downloadResponse.data;
}

// Использование
convertDocument('document.pdf').then(markdown => {
    console.log(markdown);
});
```

### cURL

```bash
# Загрузка файла
curl -X POST -F "file=@document.pdf" http://localhost:8000/api/v1/upload

# Конвертация
curl -X POST -H "Content-Type: application/json" \
     -d '{"file_id":"550e8400-e29b-41d4-a716-446655440000"}' \
     http://localhost:8000/api/v1/convert

# Скачивание результата
curl http://localhost:8000/api/v1/download/660f9511-f30c-52e5-b827-557766551111
```

## 🔧 Конфигурация API

### Лимиты
- **Максимальный размер файла**: 100MB
- **Таймаут конвертации**: 300 секунд
- **Время хранения файлов**: 24 часа
- **Максимальное количество одновременных конвертаций**: 10

### Заголовки
- **User-Agent**: Рекомендуется указывать для аналитики
- **Accept**: `application/json` для JSON ответов
- **Content-Type**: `multipart/form-data` для загрузки файлов

## 📈 Мониторинг и метрики

### Health Check
```bash
curl http://localhost:8000/health
```

### Метрики производительности
- Время конвертации по типам файлов
- Количество обработанных страниц
- Использование OCR
- Ошибки конвертации

### Логирование
- Все запросы логируются с correlation ID
- Детальные логи ошибок
- Метрики производительности

## 🚀 Интеграция

### Webhooks (планируется)
```json
{
  "event": "conversion.completed",
  "data": {
    "file_id": "550e8400-e29b-41d4-a716-446655440000",
    "markdown_file_id": "660f9511-f30c-52e5-b827-557766551111",
    "status": "completed"
  },
  "timestamp": "2025-01-15T15:30:02Z"
}
```

### Batch Processing (планируется)
```json
{
  "files": [
    {"file_id": "file1"},
    {"file_id": "file2"}
  ],
  "options": {
    "parallel": true,
    "max_workers": 5
  }
}
```

---

**REST API File Converter** предоставляет простой и мощный интерфейс для конвертации документов с поддержкой всех основных форматов и OCR технологий.

