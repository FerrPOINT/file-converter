# 🐍 Python SDK

Примеры использования File Converter API с Python. Включает базовые операции и продвинутые сценарии.

## 📦 Установка зависимостей

```bash
pip install requests python-dotenv
```

## 🚀 Базовые примеры

### 1. Простая конвертация

```python
import requests
import json

class FileConverterClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url
    
    def upload_file(self, file_path):
        """Загрузка файла"""
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{self.base_url}/upload", files=files)
            response.raise_for_status()
            return response.json()
    
    def convert_file(self, file_id):
        """Конвертация файла в Markdown"""
        response = requests.post(f"{self.base_url}/convert", 
                               json={"file_id": file_id})
        response.raise_for_status()
        return response.json()
    
    def download_result(self, markdown_file_id):
        """Скачивание результата"""
        response = requests.get(f"{self.base_url}/download/{markdown_file_id}")
        response.raise_for_status()
        return response.text

# Использование
client = FileConverterClient()

# Загрузка и конвертация
file_info = client.upload_file("document.pdf")
print(f"Файл загружен: {file_info['filename']}")

conversion_result = client.convert_file(file_info['file_id'])
print(f"Конвертация завершена за {conversion_result['conversion_time']} секунд")

markdown_content = client.download_result(conversion_result['markdown_file_id'])
print(f"Результат: {len(markdown_content)} символов")
```

### 2. Обработка ошибок

```python
import requests
import time
from typing import Optional

class FileConverterClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url
    
    def convert_with_retry(self, file_path, max_retries=3, delay=1):
        """Конвертация с повторными попытками"""
        for attempt in range(max_retries):
            try:
                # Загрузка файла
                file_info = self.upload_file(file_path)
                
                # Конвертация
                conversion_result = self.convert_file(file_info['file_id'])
                
                # Скачивание результата
                markdown_content = self.download_result(
                    conversion_result['markdown_file_id']
                )
                
                return {
                    'success': True,
                    'content': markdown_content,
                    'metadata': conversion_result
                }
                
            except requests.exceptions.RequestException as e:
                print(f"Попытка {attempt + 1} неудачна: {e}")
                if attempt < max_retries - 1:
                    time.sleep(delay * (2 ** attempt))  # Exponential backoff
                else:
                    return {
                        'success': False,
                        'error': str(e)
                    }
    
    def upload_file(self, file_path):
        """Загрузка файла с обработкой ошибок"""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(f"{self.base_url}/upload", files=files)
                
                if response.status_code == 413:
                    raise ValueError("Файл слишком большой")
                elif response.status_code == 415:
                    raise ValueError("Неподдерживаемый формат файла")
                
                response.raise_for_status()
                return response.json()
                
        except FileNotFoundError:
            raise ValueError(f"Файл не найден: {file_path}")
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Ошибка загрузки: {e}")

# Использование
client = FileConverterClient()
result = client.convert_with_retry("document.pdf")

if result['success']:
    print("Конвертация успешна!")
    print(f"Содержимое: {result['content'][:200]}...")
else:
    print(f"Ошибка: {result['error']}")
```

## 🔧 Продвинутые примеры

### 3. Batch обработка

```python
import os
import concurrent.futures
from pathlib import Path
from typing import List, Dict

class BatchConverter:
    def __init__(self, client, max_workers=5):
        self.client = client
        self.max_workers = max_workers
    
    def convert_directory(self, directory_path: str) -> List[Dict]:
        """Конвертация всех файлов в директории"""
        directory = Path(directory_path)
        files = [f for f in directory.iterdir() if f.is_file()]
        
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_file = {
                executor.submit(self.client.convert_with_retry, str(file)): file 
                for file in files
            }
            
            for future in concurrent.futures.as_completed(future_to_file):
                file = future_to_file[future]
                try:
                    result = future.result()
                    results.append({
                        'file': str(file),
                        'result': result
                    })
                except Exception as e:
                    results.append({
                        'file': str(file),
                        'result': {'success': False, 'error': str(e)}
                    })
        
        return results
    
    def save_results(self, results: List[Dict], output_dir: str):
        """Сохранение результатов в файлы"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        for item in results:
            if item['result']['success']:
                file_name = Path(item['file']).stem + '.md'
                output_file = output_path / file_name
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(item['result']['content'])
                
                print(f"Сохранено: {output_file}")

# Использование
client = FileConverterClient()
batch_converter = BatchConverter(client)

# Конвертация всех файлов в директории
results = batch_converter.convert_directory("./documents")

# Сохранение результатов
batch_converter.save_results(results, "./converted")

# Статистика
successful = sum(1 for r in results if r['result']['success'])
print(f"Успешно конвертировано: {successful}/{len(results)} файлов")
```

### 4. Мониторинг прогресса

```python
import time
from typing import Callable

class ProgressConverter:
    def __init__(self, client):
        self.client = client
    
    def convert_with_progress(self, file_path: str, 
                            progress_callback: Callable[[str, float], None] = None):
        """Конвертация с отслеживанием прогресса"""
        
        def update_progress(stage: str, progress: float):
            if progress_callback:
                progress_callback(stage, progress)
            else:
                print(f"{stage}: {progress:.1%}")
        
        try:
            update_progress("Загрузка файла", 0.0)
            file_info = self.client.upload_file(file_path)
            update_progress("Файл загружен", 0.3)
            
            update_progress("Конвертация", 0.3)
            conversion_result = self.client.convert_file(file_info['file_id'])
            update_progress("Конвертация завершена", 0.8)
            
            update_progress("Скачивание результата", 0.8)
            markdown_content = self.client.download_result(
                conversion_result['markdown_file_id']
            )
            update_progress("Готово", 1.0)
            
            return {
                'success': True,
                'content': markdown_content,
                'metadata': conversion_result
            }
            
        except Exception as e:
            update_progress("Ошибка", 0.0)
            return {
                'success': False,
                'error': str(e)
            }

# Использование с callback
def progress_callback(stage: str, progress: float):
    print(f"📄 {stage}: {progress:.1%}")

converter = ProgressConverter(FileConverterClient())
result = converter.convert_with_progress("document.pdf", progress_callback)
```

### 5. Анализ результатов

```python
import re
from collections import Counter
from typing import Dict, List

class MarkdownAnalyzer:
    def __init__(self, content: str):
        self.content = content
    
    def get_statistics(self) -> Dict:
        """Получение статистики по Markdown контенту"""
        lines = self.content.split('\n')
        
        # Подсчет элементов
        headers = len(re.findall(r'^#+\s', self.content, re.MULTILINE))
        links = len(re.findall(r'\[.*?\]\(.*?\)', self.content))
        images = len(re.findall(r'!\[.*?\]\(.*?\)', self.content))
        tables = len(re.findall(r'\|.*\|', self.content))
        
        # Анализ языка
        russian_chars = len(re.findall(r'[а-яё]', self.content, re.IGNORECASE))
        english_chars = len(re.findall(r'[a-z]', self.content, re.IGNORECASE))
        
        return {
            'total_lines': len(lines),
            'total_chars': len(self.content),
            'headers': headers,
            'links': links,
            'images': images,
            'tables': tables,
            'russian_ratio': russian_chars / (russian_chars + english_chars) if (russian_chars + english_chars) > 0 else 0,
            'english_ratio': english_chars / (russian_chars + english_chars) if (russian_chars + english_chars) > 0 else 0
        }
    
    def extract_tables(self) -> List[Dict]:
        """Извлечение таблиц из Markdown"""
        tables = []
        lines = self.content.split('\n')
        
        current_table = []
        in_table = False
        
        for line in lines:
            if '|' in line and line.strip():
                if not in_table:
                    in_table = True
                    current_table = []
                current_table.append(line)
            else:
                if in_table and current_table:
                    # Обработка таблицы
                    if len(current_table) >= 2:  # Заголовок + разделитель
                        headers = [cell.strip() for cell in current_table[0].split('|')[1:-1]]
                        rows = []
                        
                        for row_line in current_table[2:]:  # Пропускаем разделитель
                            if '|' in row_line:
                                row = [cell.strip() for cell in row_line.split('|')[1:-1]]
                                rows.append(row)
                        
                        tables.append({
                            'headers': headers,
                            'rows': rows,
                            'row_count': len(rows)
                        })
                    
                    current_table = []
                    in_table = False
        
        return tables
    
    def find_ocr_text(self) -> List[str]:
        """Поиск текста, извлеченного через OCR"""
        ocr_patterns = [
            r'## OCR.*?\n(.*?)(?=\n##|\Z)',
            r'### Извлеченный текст.*?\n(.*?)(?=\n###|\Z)',
            r'**OCR результат:**\s*(.*?)(?=\n\n|\Z)'
        ]
        
        ocr_texts = []
        for pattern in ocr_patterns:
            matches = re.findall(pattern, self.content, re.DOTALL | re.IGNORECASE)
            ocr_texts.extend(matches)
        
        return [text.strip() for text in ocr_texts if text.strip()]

# Использование
client = FileConverterClient()
result = client.convert_with_retry("document.pdf")

if result['success']:
    analyzer = MarkdownAnalyzer(result['content'])
    
    # Статистика
    stats = analyzer.get_statistics()
    print(f"📊 Статистика:")
    print(f"  Строк: {stats['total_lines']}")
    print(f"  Символов: {stats['total_chars']}")
    print(f"  Заголовков: {stats['headers']}")
    print(f"  Таблиц: {stats['tables']}")
    print(f"  Русский текст: {stats['russian_ratio']:.1%}")
    
    # Таблицы
    tables = analyzer.extract_tables()
    print(f"📋 Найдено таблиц: {len(tables)}")
    
    # OCR текст
    ocr_texts = analyzer.find_ocr_text()
    print(f"🔍 OCR текстов: {len(ocr_texts)}")
```

## 🔧 Конфигурация

### 6. Конфигурируемый клиент

```python
import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class ConverterConfig:
    base_url: str = "http://localhost:8000/api/v1"
    timeout: int = 300
    max_retries: int = 3
    retry_delay: int = 1
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    
    @classmethod
    def from_env(cls):
        """Создание конфигурации из переменных окружения"""
        return cls(
            base_url=os.getenv('CONVERTER_API_URL', cls.base_url),
            timeout=int(os.getenv('CONVERTER_TIMEOUT', cls.timeout)),
            max_retries=int(os.getenv('CONVERTER_MAX_RETRIES', cls.max_retries)),
            retry_delay=int(os.getenv('CONVERTER_RETRY_DELAY', cls.retry_delay)),
            max_file_size=int(os.getenv('CONVERTER_MAX_FILE_SIZE', cls.max_file_size))
        )

class ConfigurableConverter:
    def __init__(self, config: Optional[ConverterConfig] = None):
        self.config = config or ConverterConfig.from_env()
        self.client = FileConverterClient(self.config.base_url)
    
    def convert_file(self, file_path: str):
        """Конвертация с конфигурацией"""
        # Проверка размера файла
        file_size = os.path.getsize(file_path)
        if file_size > self.config.max_file_size:
            raise ValueError(f"Файл слишком большой: {file_size} > {self.config.max_file_size}")
        
        return self.client.convert_with_retry(
            file_path, 
            max_retries=self.config.max_retries,
            delay=self.config.retry_delay
        )

# Использование
config = ConverterConfig(
    base_url="http://production-api:8000/api/v1",
    timeout=600,
    max_retries=5
)

converter = ConfigurableConverter(config)
result = converter.convert_file("large_document.pdf")
```

## 📊 Логирование

### 7. Клиент с логированием

```python
import logging
import json
from datetime import datetime

class LoggingConverter:
    def __init__(self, client, log_level=logging.INFO):
        self.client = client
        self.logger = logging.getLogger('FileConverter')
        self.logger.setLevel(log_level)
        
        # Настройка форматирования
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def convert_with_logging(self, file_path: str):
        """Конвертация с подробным логированием"""
        start_time = datetime.now()
        self.logger.info(f"Начало конвертации: {file_path}")
        
        try:
            # Загрузка
            self.logger.info("Загрузка файла...")
            file_info = self.client.upload_file(file_path)
            self.logger.info(f"Файл загружен: {file_info['filename']} ({file_info['size']} bytes)")
            
            # Конвертация
            self.logger.info("Начало конвертации...")
            conversion_result = self.client.convert_file(file_info['file_id'])
            self.logger.info(f"Конвертация завершена за {conversion_result['conversion_time']} секунд")
            
            # Скачивание
            self.logger.info("Скачивание результата...")
            markdown_content = self.client.download_result(
                conversion_result['markdown_file_id']
            )
            
            # Статистика
            duration = (datetime.now() - start_time).total_seconds()
            self.logger.info(f"Конвертация завершена успешно за {duration:.2f} секунд")
            self.logger.info(f"Результат: {len(markdown_content)} символов")
            
            return {
                'success': True,
                'content': markdown_content,
                'metadata': conversion_result,
                'duration': duration
            }
            
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Ошибка конвертации после {duration:.2f} секунд: {e}")
            return {
                'success': False,
                'error': str(e),
                'duration': duration
            }

# Использование
client = FileConverterClient()
logging_converter = LoggingConverter(client)

result = logging_converter.convert_with_logging("document.pdf")
```

---

**Python SDK** предоставляет мощные инструменты для интеграции File Converter в ваши Python приложения с поддержкой batch обработки, мониторинга прогресса и подробного логирования.

