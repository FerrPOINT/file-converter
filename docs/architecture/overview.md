# 🏗️ Архитектура системы

File Converter построен на принципах модульности, масштабируемости и высокой производительности. Система использует специализированные "Iron Technologies" для каждого типа документа.

## 🎯 Архитектурные принципы

### 1. **Модульность**
- Каждый формат обрабатывается специализированным движком
- Независимые компоненты с четкими интерфейсами
- Возможность добавления новых форматов без изменения существующего кода

### 2. **Производительность**
- Асинхронная обработка через FastAPI
- Оптимизированные алгоритмы извлечения контента
- Кэширование результатов конвертации

### 3. **Надежность**
- Graceful degradation при ошибках
- Fallback механизмы для сложных документов
- Comprehensive error handling и логирование

### 4. **Расширяемость**
- Plugin-архитектура для новых движков
- Конфигурируемые параметры обработки
- API-first подход для интеграций

## 🏛️ Общая архитектура

```mermaid
graph TB
    subgraph "Client Layer"
        A[Web Browser]
        B[API Client]
        C[Mobile App]
    end
    
    subgraph "Presentation Layer"
        D[Streamlit UI]
        E[FastAPI REST API]
        F[API Documentation]
    end
    
    subgraph "Application Layer"
        G[Upload Service]
        H[Conversion Service]
        I[Download Service]
        J[Validation Service]
    end
    
    subgraph "Business Logic Layer"
        K[Iron Conversion Service]
        L[File Management]
        M[OCR Processing]
        N[Language Detection]
    end
    
    subgraph "Engine Layer"
        O[PDF Engine]
        P[DOCX Engine]
        Q[Excel Engine]
        R[PowerPoint Engine]
        S[HTML Engine]
        T[Pandoc Engine]
    end
    
    subgraph "Infrastructure Layer"
        U[File Storage]
        V[Tesseract OCR]
        W[Pandoc]
        X[System Libraries]
    end
    
    A --> D
    B --> E
    C --> E
    D --> E
    E --> G
    E --> H
    E --> I
    G --> L
    H --> K
    I --> L
    K --> O
    K --> P
    K --> Q
    K --> R
    K --> S
    K --> T
    K --> M
    M --> V
    T --> W
    O --> X
    P --> X
    Q --> X
    R --> X
    S --> X
```

## 🔧 Компоненты системы

### Presentation Layer

#### Streamlit UI
- **Назначение**: Веб-интерфейс для пользователей
- **Технологии**: Streamlit, HTML, CSS, JavaScript
- **Функции**: Загрузка файлов, отображение результатов, управление процессом

#### FastAPI REST API
- **Назначение**: RESTful API для интеграций
- **Технологии**: FastAPI, Pydantic, Uvicorn
- **Функции**: Upload, Convert, Download endpoints

### Application Layer

#### Upload Service
- **Назначение**: Обработка загружаемых файлов
- **Функции**: Валидация, сохранение, метаданные

#### Conversion Service
- **Назначение**: Оркестрация процесса конвертации
- **Функции**: Выбор движка, обработка ошибок, логирование

#### Download Service
- **Назначение**: Предоставление результатов
- **Функции**: Кэширование, сжатие, безопасность

### Business Logic Layer

#### Iron Conversion Service
- **Назначение**: Центральный сервис конвертации
- **Функции**: Выбор движка, fallback логика, метрики

#### OCR Processing
- **Назначение**: Распознавание текста в изображениях
- **Технологии**: Tesseract OCR, PIL, OpenCV
- **Функции**: Предобработка, распознавание, постобработка

#### Language Detection
- **Назначение**: Определение языка для OCR
- **Функции**: Анализ текста, выбор оптимальной конфигурации

### Engine Layer

#### PDF Engine
- **Библиотека**: pdfplumber
- **Функции**: Извлечение текста, таблиц, изображений, OCR
- **Особенности**: Множественные стратегии извлечения

#### DOCX Engine
- **Библиотека**: python-docx
- **Функции**: Текст, стили, таблицы, изображения
- **Особенности**: Сохранение структуры документа

#### Excel Engine
- **Библиотека**: pandas + openpyxl
- **Функции**: Листы, таблицы, форматирование
- **Особенности**: Многолистовые файлы

#### PowerPoint Engine
- **Библиотека**: python-pptx
- **Функции**: Слайды, заметки, изображения
- **Особенности**: Сохранение иерархии

#### HTML Engine
- **Библиотека**: BeautifulSoup
- **Функции**: Парсинг HTML, извлечение контента
- **Особенности**: Обработка CSS, JavaScript

#### Pandoc Engine
- **Библиотека**: pypandoc
- **Функции**: Универсальная конвертация
- **Особенности**: Поддержка сложных форматов

## 🔄 Поток данных

### 1. Загрузка файла
```
Client → Upload Service → File Storage → File ID
```

### 2. Конвертация
```
File ID → Conversion Service → Iron Conversion Service → Engine → Markdown
```

### 3. Скачивание
```
Markdown File ID → Download Service → Client
```

## 📊 Производительность

### Метрики системы
- **Время конвертации PDF**: 2-5 секунд (обычный), 30-60 секунд (с OCR)
- **Пропускная способность**: до 10 файлов одновременно
- **Размер файлов**: до 100MB
- **Точность OCR**: 85-95% для русского текста

### Оптимизации
- **Кэширование**: Результаты конвертации
- **Ленивая загрузка**: Большие файлы по частям
- **Таймауты**: Предотвращение зависания
- **Лимиты**: Контроль ресурсов

## 🔒 Безопасность

### Защита данных
- **Валидация файлов**: Проверка типов и размеров
- **Изоляция**: Docker контейнеры
- **Временные файлы**: Автоматическая очистка
- **Логирование**: Аудит операций

### Обработка ошибок
- **Graceful degradation**: Fallback механизмы
- **Error boundaries**: Изоляция ошибок
- **Retry logic**: Повторные попытки
- **Monitoring**: Отслеживание проблем

## 🚀 Масштабирование

### Горизонтальное масштабирование
- **Load balancing**: Распределение нагрузки
- **Microservices**: Разделение на сервисы
- **Message queues**: Асинхронная обработка
- **Database**: Централизованное хранение

### Вертикальное масштабирование
- **Resource limits**: Ограничения ресурсов
- **Memory optimization**: Оптимизация памяти
- **CPU optimization**: Оптимизация процессора
- **I/O optimization**: Оптимизация ввода/вывода

## 🔧 Конфигурация

### Переменные окружения
```bash
# Основные настройки
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501

# OCR настройки
TESSERACT_LANG=rus+eng
OCR_TIMEOUT=30
MAX_OCR_PAGES=200

# Производительность
MAX_FILE_SIZE=100MB
CONVERSION_TIMEOUT=300
```

### Конфигурационные файлы
- **Docker**: Dockerfile, docker-compose.yml
- **Python**: config.py, settings.py
- **System**: /etc/tesseract/, /usr/share/tesseract-ocr/

## 📈 Мониторинг

### Метрики
- **Performance**: Время обработки, пропускная способность
- **Quality**: Точность OCR, качество конвертации
- **Reliability**: Доступность, ошибки
- **Usage**: Статистика использования

### Логирование
- **Structured logs**: JSON формат
- **Log levels**: DEBUG, INFO, WARNING, ERROR
- **Correlation IDs**: Отслеживание запросов
- **Centralized logging**: ELK Stack, Fluentd

---

**Архитектура File Converter** обеспечивает высокую производительность, надежность и расширяемость для профессиональной конвертации документов.

