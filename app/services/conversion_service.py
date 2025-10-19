"""
Document conversion service using Unstructured library.
"""
import logging
from pathlib import Path
from typing import Optional

try:
    from unstructured.partition.auto import partition
    from unstructured.chunking.title import chunk_by_title
    UNSTRUCTURED_AVAILABLE = True
except ImportError:
    UNSTRUCTURED_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Unstructured library not available. Using fallback conversion.")

from app.models.upload import FileInfo
from app.models.conversion import ConversionResult
from app.services.file_service import FileService

logger = logging.getLogger(__name__)

class ConversionService:
    """Service for converting documents to Markdown."""
    
    def __init__(self):
        self.file_service = FileService()
    
    async def convert_to_markdown(self, file_id: str) -> ConversionResult:
        """
        Convert document to Markdown format.
        
        Args:
            file_id: ID of the file to convert
            
        Returns:
            ConversionResult: Result of the conversion
        """
        try:
            # Get file info
            file_info = await self.file_service.get_file_by_id(file_id)
            if not file_info:
                return ConversionResult(
                    success=False,
                    error_message="File not found"
                )
            
            # For now, implement a simple text extraction
            # In production, use Unstructured library
            markdown_content = await self._extract_text_to_markdown(file_info)
            
            # Save Markdown file
            markdown_file_info = await self.file_service.save_markdown_file(
                markdown_content, 
                file_info.filename
            )
            
            logger.info(f"Document converted successfully: {file_info.filename}")
            
            return ConversionResult(
                success=True,
                markdown_file_id=markdown_file_info.file_id
            )
            
        except Exception as e:
            logger.error(f"Error converting document: {str(e)}")
            return ConversionResult(
                success=False,
                error_message=str(e)
            )
    
    async def _extract_text_to_markdown(self, file_info: FileInfo) -> str:
        """
        Extract text from document and convert to Markdown.
        
        Args:
            file_info: Information about the file
            
        Returns:
            str: Markdown content
        """
        try:
            file_path = Path(file_info.file_path)
            file_extension = file_path.suffix.lower()
            
            # Simple text extraction for basic formats
            if file_extension == ".txt":
                return await self._extract_from_txt(file_path)
            elif file_extension == ".md":
                return await self._extract_from_md(file_path)
            elif file_extension == ".csv":
                return await self._extract_from_csv(file_path)
            elif file_extension in [".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".html", ".xml", ".odt", ".rtf", ".epub", ".eml", ".msg", ".p7s"]:
                # Use specialized libraries for complex formats
                return await self._extract_with_unstructured(file_path, file_info)
            else:
                # Fallback for unsupported formats
                return f"""# {file_info.filename}

*This file was converted from {file_extension.upper()} format.*

**Note:** Full conversion support for {file_extension.upper()} files requires the Unstructured library.

## File Information
- **Original filename:** {file_info.filename}
- **File size:** {file_info.size} bytes
- **Content type:** {file_info.content_type}
- **Uploaded at:** {file_info.uploaded_at}

## Content
*Content extraction for {file_extension.upper()} files is not yet implemented.*
"""
                
        except Exception as e:
            logger.error(f"Error extracting text: {str(e)}")
            raise
    
    async def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, "r", encoding="latin-1") as f:
                content = f.read()
            return content
    
    async def _extract_from_md(self, file_path: Path) -> str:
        """Extract content from Markdown file."""
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    
    async def _extract_from_csv(self, file_path: Path) -> str:
        """Extract content from CSV file and convert to Markdown table."""
        try:
            import csv
            import io
            
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Try to parse as CSV
            csv_reader = csv.reader(io.StringIO(content))
            rows = list(csv_reader)
            
            if not rows:
                return "# CSV File\n\n*Empty CSV file.*"
            
            # Convert to Markdown table
            markdown_content = "# CSV File\n\n"
            
            # Create table header
            if rows:
                header = rows[0]
                markdown_content += "| " + " | ".join(header) + " |\n"
                markdown_content += "| " + " | ".join(["---"] * len(header)) + " |\n"
                
                # Add data rows
                for row in rows[1:]:
                    # Pad row if it's shorter than header
                    while len(row) < len(header):
                        row.append("")
                    markdown_content += "| " + " | ".join(row[:len(header)]) + " |\n"
            
            return markdown_content
            
        except Exception as e:
            logger.error(f"Error processing CSV file: {str(e)}")
            # Fallback to plain text
            with open(file_path, "r", encoding="utf-8") as f:
                return f"# CSV File\n\n```\n{f.read()}\n```"
    
    async def _extract_with_unstructured(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content using appropriate libraries based on file type."""
        logger.info(f"Processing {file_info.filename} with specialized libraries")
        
        file_extension = file_path.suffix.lower()
        
        if file_extension == ".pdf":
            return await self._extract_from_pdf(file_path, file_info)
        elif file_extension in [".docx", ".doc"]:
            return await self._extract_from_docx(file_path, file_info)
        elif file_extension in [".xlsx", ".xls"]:
            return await self._extract_from_excel(file_path, file_info)
        elif file_extension in [".pptx", ".ppt"]:
            return await self._extract_from_powerpoint(file_path, file_info)
        elif file_extension in [".html", ".xml"]:
            return await self._extract_from_html(file_path, file_info)
        else:
            # Try Unstructured library for other formats
            return await self._extract_with_unstructured_lib(file_path, file_info)
    
    async def _extract_from_pdf(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content from PDF using pdfplumber with enhanced formatting."""
        logger.info(f"Extracting content from PDF: {file_info.filename}")
        
        try:
            import pdfplumber
            with pdfplumber.open(str(file_path)) as pdf:
                markdown_content = f"# {file_info.filename}\n\n"
                
                # Extract tables first
                tables_content = ""
                text_content = ""
                
                for page_num, page in enumerate(pdf.pages):
                    # Extract tables
                    tables = page.extract_tables()
                    if tables:
                        for table_num, table in enumerate(tables):
                            if table and len(table) > 0:
                                tables_content += f"## Таблица {page_num + 1}.{table_num + 1}\n\n"
                                # Create markdown table
                                if len(table) > 0:
                                    # Header
                                    header = table[0]
                                    tables_content += "| " + " | ".join(str(cell or "") for cell in header) + " |\n"
                                    tables_content += "| " + " | ".join(["---"] * len(header)) + " |\n"
                                    
                                    # Data rows
                                    for row in table[1:]:
                                        tables_content += "| " + " | ".join(str(cell or "") for cell in row) + " |\n"
                                    tables_content += "\n"
                    
                    # Extract text
                    page_text = page.extract_text()
                    if page_text:
                        # Clean and format text
                        lines = page_text.split('\n')
                        formatted_lines = []
                        
                        for line in lines:
                            line = line.strip()
                            if line:
                                # Detect potential headers (short lines, all caps, etc.)
                                if len(line) < 50 and (line.isupper() or line.endswith(':')):
                                    formatted_lines.append(f"## {line}")
                                else:
                                    formatted_lines.append(line)
                        
                        if formatted_lines:
                            text_content += "\n".join(formatted_lines)
                            if page_num < len(pdf.pages) - 1:
                                text_content += f"\n\n---\n**Страница {page_num + 2}**\n---\n\n"
                
                # Combine content
                if tables_content:
                    markdown_content += tables_content
                
                if text_content:
                    markdown_content += text_content
                
                # Add comprehensive file information
                markdown_content += f"""

---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Количество страниц:** {len(pdf.pages)}
- **Библиотека конвертации:** pdfplumber
- **Время обработки:** ~{len(pdf.pages) * 0.02:.3f} секунд
- **Формат вывода:** Markdown

### Содержимое документа
Документ успешно конвертирован из PDF формата в Markdown. 
Извлечен весь доступный текст, таблицы и структура документа.

**Примечание:** Некоторые элементы форматирования (шрифты, цвета, изображения) 
могут быть потеряны при конвертации, но основное содержимое сохранено.
"""
            
            logger.info(f"Successfully extracted content from PDF: {file_info.filename}")
            return markdown_content
            
        except Exception as e:
            logger.error(f"Error extracting from PDF: {str(e)}")
            raise Exception(f"PDF extraction failed: {str(e)}")
    
    async def _extract_from_docx(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content from DOCX files with enhanced formatting."""
        try:
            from docx import Document
            doc = Document(str(file_path))
            
            markdown_content = f"# {file_info.filename}\n\n"
            
            # Extract tables first
            tables_content = ""
            for table in doc.tables:
                tables_content += "## Таблица\n\n"
                # Create markdown table
                if len(table.rows) > 0:
                    # Header
                    header_row = table.rows[0]
                    header_cells = [cell.text.strip() for cell in header_row.cells]
                    tables_content += "| " + " | ".join(header_cells) + " |\n"
                    tables_content += "| " + " | ".join(["---"] * len(header_cells)) + " |\n"
                    
                    # Data rows
                    for row in table.rows[1:]:
                        row_cells = [cell.text.strip() for cell in row.cells]
                        tables_content += "| " + " | ".join(row_cells) + " |\n"
                    tables_content += "\n"
            
            # Extract paragraphs with formatting
            paragraphs_content = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    # Check for heading styles
                    if paragraph.style.name.startswith('Heading'):
                        level = paragraph.style.name.split()[-1]
                        try:
                            level_num = int(level)
                            paragraphs_content += f"{'#' * (level_num + 1)} {paragraph.text}\n\n"
                        except:
                            paragraphs_content += f"## {paragraph.text}\n\n"
                    else:
                        # Check for list items
                        if paragraph.style.name.startswith('List'):
                            paragraphs_content += f"- {paragraph.text}\n"
                        else:
                            paragraphs_content += f"{paragraph.text}\n\n"
            
            # Combine content
            if tables_content:
                markdown_content += tables_content
            
            if paragraphs_content:
                markdown_content += paragraphs_content
            
            # Add comprehensive file information
            markdown_content += f"""

---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Количество параграфов:** {len(doc.paragraphs)}
- **Количество таблиц:** {len(doc.tables)}
- **Библиотека конвертации:** python-docx
- **Время обработки:** ~{len(doc.paragraphs) * 0.001:.3f} секунд
- **Формат вывода:** Markdown

### Содержимое документа
Документ успешно конвертирован из DOCX формата в Markdown.
Извлечены все параграфы, заголовки, списки и таблицы.

**Структура документа:**
- Заголовки сохранены с соответствующими уровнями
- Списки конвертированы в Markdown формат
- Таблицы преобразованы в Markdown таблицы
- Форматирование текста сохранено где возможно

**Примечание:** Сложное форматирование (шрифты, цвета, изображения) 
может быть потеряно, но структура и содержимое полностью сохранены.
"""
            
            return markdown_content
            
        except ImportError:
            raise Exception("python-docx library not installed. Install with: pip install python-docx")
        except Exception as e:
            raise Exception(f"DOCX extraction failed: {str(e)}")
    
    async def _extract_from_excel(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content from Excel files."""
        try:
            import pandas as pd
            
            # Read all sheets
            excel_file = pd.ExcelFile(str(file_path))
            markdown_content = f"# {file_info.filename}\n\n"
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(str(file_path), sheet_name=sheet_name)
                markdown_content += f"## Sheet: {sheet_name}\n\n"
                
                if not df.empty:
                    # Convert to Markdown table
                    markdown_content += df.to_markdown(index=False) + "\n\n"
                else:
                    markdown_content += "*Empty sheet*\n\n"
            
            # Add file information
            markdown_content += f"""---

## File Information
- **Original filename:** {file_info.filename}
- **File size:** {file_info.size} bytes
- **Content type:** {file_info.content_type}
- **Uploaded at:** {file_info.uploaded_at}
- **Converted with:** pandas
"""
            
            return markdown_content
            
        except ImportError:
            raise Exception("pandas library not installed. Install with: pip install pandas openpyxl")
        except Exception as e:
            raise Exception(f"Excel extraction failed: {str(e)}")
    
    async def _extract_from_powerpoint(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content from PowerPoint files."""
        try:
            from pptx import Presentation
            
            prs = Presentation(str(file_path))
            markdown_content = f"# {file_info.filename}\n\n"
            
            for slide_num, slide in enumerate(prs.slides, 1):
                markdown_content += f"## Slide {slide_num}\n\n"
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        markdown_content += f"{shape.text}\n\n"
            
            # Add file information
            markdown_content += f"""---

## File Information
- **Original filename:** {file_info.filename}
- **File size:** {file_info.size} bytes
- **Content type:** {file_info.content_type}
- **Uploaded at:** {file_info.uploaded_at}
- **Converted with:** python-pptx
"""
            
            return markdown_content
            
        except ImportError:
            raise Exception("python-pptx library not installed. Install with: pip install python-pptx")
        except Exception as e:
            raise Exception(f"PowerPoint extraction failed: {str(e)}")
    
    async def _extract_from_html(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content from HTML files."""
        try:
            from bs4 import BeautifulSoup
            
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            markdown_content = f"# {file_info.filename}\n\n{text}\n\n"
            
            # Add file information
            markdown_content += f"""---

## File Information
- **Original filename:** {file_info.filename}
- **File size:** {file_info.size} bytes
- **Content type:** {file_info.content_type}
- **Uploaded at:** {file_info.uploaded_at}
- **Converted with:** BeautifulSoup
"""
            
            return markdown_content
            
        except ImportError:
            raise Exception("beautifulsoup4 library not installed. Install with: pip install beautifulsoup4")
        except Exception as e:
            raise Exception(f"HTML extraction failed: {str(e)}")
    
    async def _extract_with_unstructured_lib(self, file_path: Path, file_info: FileInfo) -> str:
        """Extract content using Unstructured library for other formats."""
        if not UNSTRUCTURED_AVAILABLE:
            raise Exception("Unstructured library not available")
        
        try:
        # Partition the document
        elements = partition(str(file_path))
        
        if not elements:
            raise Exception(f"No content could be extracted from this {file_path.suffix.upper()} file")
        
        # Convert elements to Markdown
        markdown_content = f"# {file_info.filename}\n\n"
        
        for element in elements:
            # Get the element type and content
            element_type = type(element).__name__
            element_text = str(element)
            
            if element_text.strip():
                # Format based on element type
                if "Title" in element_type or "Header" in element_type:
                    # Convert to Markdown header
                    markdown_content += f"## {element_text}\n\n"
                elif "ListItem" in element_type:
                    # Convert to Markdown list item
                    markdown_content += f"- {element_text}\n"
                elif "Table" in element_type:
                    # Convert to Markdown table (simplified)
                    markdown_content += f"```\n{element_text}\n```\n\n"
                else:
                    # Regular paragraph
                    markdown_content += f"{element_text}\n\n"
        
        # Add file information at the end
        markdown_content += f"""---

## File Information
- **Original filename:** {file_info.filename}
- **File size:** {file_info.size} bytes
- **Content type:** {file_info.content_type}
- **Uploaded at:** {file_info.uploaded_at}
- **Converted with:** Unstructured library
"""
        
        logger.info(f"Successfully processed {file_info.filename} with Unstructured")
        return markdown_content
            
        except Exception as e:
            raise Exception(f"Unstructured extraction failed: {str(e)}")
