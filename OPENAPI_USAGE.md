# 📋 OpenAPI Schema для Document Converter API

## 🚀 **Описание**

Создана полная OpenAPI 3.0.3 схема для сервиса конвертации документов в Markdown формат. Схема включает все эндпоинты, модели данных, примеры и документацию.

## 📁 **Файлы**

- `openapi-schema.yaml` - основная OpenAPI схема
- `OPENAPI_USAGE.md` - документация по использованию

## 🔧 **Основные компоненты**

### **1. Информация о сервисе**
- **Название**: Document Converter API
- **Версия**: 1.0.0
- **Описание**: API для конвертации документов в Markdown
- **Поддерживаемые форматы**: PDF, DOCX, XLSX, PPTX, HTML, TXT, CSV и др.

### **2. Серверы**
- **Development**: `http://localhost:8000`
- **Production**: `https://api.example.com`

### **3. Эндпоинты**

#### **🏥 Health Check**
- `GET /` - корневая информация
- `GET /health` - проверка состояния

#### **📤 Upload**
- `POST /api/v1/upload` - загрузка файла
- `POST /api/v1/upload-simple` - простая загрузка (тестирование)

#### **🔄 Conversion**
- `POST /api/v1/convert` - конвертация в Markdown

#### **📥 Download**
- `GET /api/v1/download/{file_id}` - скачивание результата

### **4. Модели данных**

#### **ConversionRequest**
```yaml
type: object
required: [file_id]
properties:
  file_id:
    type: string
    format: uuid
```

#### **ConversionResponse**
```yaml
type: object
required: [file_id, conversion_status, markdown_file_id, processing_time]
properties:
  file_id: string (uuid)
  conversion_status: string (success/failed)
  markdown_file_id: string (uuid)
  processing_time: number (float)
  converted_at: string (date-time)
```

#### **FileUploadResponse**
```yaml
type: object
required: [file_id, filename, size, status]
properties:
  file_id: string (uuid)
  filename: string
  size: integer
  status: string (uploaded/processing/failed)
  uploaded_at: string (date-time)
```

### **5. Коды ошибок**

- **400** - Bad Request (валидация файла)
- **404** - Not Found (файл не найден)
- **500** - Internal Server Error

## 🛠️ **Использование**

### **1. Swagger UI**
```bash
# Запуск с Swagger UI
python -m uvicorn app.main:app --reload
# Откройте: http://localhost:8000/docs
```

### **2. Валидация схемы**
```bash
# Проверка валидности YAML
python -c "import yaml; yaml.safe_load(open('openapi-schema.yaml', 'r', encoding='utf-8'))"
```

### **3. Генерация клиента**
```bash
# Использование openapi-generator
openapi-generator generate -i openapi-schema.yaml -g python -o ./client
```

## 📋 **Примеры использования**

### **Загрузка файла**
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@document.pdf"
```

### **Конвертация файла**
```bash
curl -X POST "http://localhost:8000/api/v1/convert" \
     -H "Content-Type: application/json" \
     -d '{"file_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

### **Скачивание результата**
```bash
curl -X GET "http://localhost:8000/api/v1/download/661e8511-f30c-41d4-a716-557788990000"
```

## 🔒 **Безопасность**

- **API Key**: `X-API-Key` header
- **Rate Limiting**: 5 запросов за 15 минут
- **File Size Limit**: 50MB
- **File Lifetime**: 24 часа

## 📊 **Поддерживаемые форматы**

### **Microsoft Office**
- DOC, DOCX, XLS, XLSX, PPT, PPTX

### **Open Office**
- ODT

### **PDF и текстовые**
- PDF, TXT, CSV, TSV, RTF

### **Разметка**
- HTML, XML, MD, RST, ORG

### **Электронные книги**
- EPUB, EML, MSG, P7S

### **Изображения**
- BMP, JPEG, JPG, PNG, TIFF, HEIC

## 🎯 **Особенности**

- ✅ Полная поддержка русского языка
- ✅ Сохранение структуры документа
- ✅ OCR для изображений
- ✅ Высокое качество конвертации
- ✅ Валидация и проверка безопасности
- ✅ Промышленные библиотеки (Iron Technologies)

## 📚 **Дополнительные ресурсы**

- [OpenAPI Specification](https://swagger.io/specification/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Swagger UI](https://swagger.io/tools/swagger-ui/)
- [OpenAPI Generator](https://openapi-generator.tech/)
