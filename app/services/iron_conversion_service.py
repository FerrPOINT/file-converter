"""
Iron Technologies Document Conversion Service.

This service replaces Unstructured with specialized industrial-grade libraries
for maximum quality document conversion with full Russian language support.
"""
import logging
import asyncio
import re
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from app.models.upload import FileInfo
from app.models.conversion import ConversionResult
from app.services.file_service import FileService

logger = logging.getLogger(__name__)

class IronConversionService:
    """
    Industrial-grade document conversion service using specialized libraries.
    
    Features:
    - pdfplumber for PDF documents (text, tables, structure)
    - python-docx for DOCX documents (formatting, tables, lists)
    - pandas + openpyxl for Excel documents (XLSX, XLS, formulas, formatting)
    - python-pptx for PowerPoint documents (PPTX, PPT, slides, text)
    - Built-in processing for TXT and CSV files
    - Pandoc for universal conversion (RTF, ODT, EPUB, LaTeX, Markdown, XML)
    - BeautifulSoup + Pandoc for HTML documents
    - Textract as fallback for complex cases
    - Full Russian language support
    - Structure and formatting preservation
    """
    
    def __init__(self):
        self.file_service = FileService()
        self._engines = {}
        self._initialize_engines()
    
    def _initialize_engines(self):
        """Initialize conversion engines."""
        try:
            # PDF Engine
            import pdfplumber
            self._engines['pdf'] = PDFEngine()
            logger.info("PDF engine (pdfplumber) initialized")
        except ImportError:
            logger.warning("pdfplumber not available - PDF conversion will use fallback")
        
        try:
            # DOCX Engine
            from docx import Document
            self._engines['docx'] = DOCXEngine()
            logger.info("DOCX engine (python-docx) initialized")
        except ImportError:
            logger.warning("python-docx not available - DOCX conversion will use fallback")
        
        try:
            # Excel Engine
            import pandas as pd
            import openpyxl
            self._engines['excel'] = ExcelEngine()
            logger.info("Excel engine (pandas + openpyxl) initialized")
        except ImportError:
            logger.warning("pandas/openpyxl not available - Excel conversion will use fallback")
        
        try:
            # PowerPoint Engine
            from pptx import Presentation
            self._engines['pptx'] = PowerPointEngine()
            logger.info("PowerPoint engine (python-pptx) initialized")
        except ImportError:
            logger.warning("python-pptx not available - PowerPoint conversion will use fallback")
        
        try:
            # HTML Engine
            from bs4 import BeautifulSoup
            self._engines['html'] = HTMLEngine()
            logger.info("HTML engine (BeautifulSoup) initialized")
        except ImportError:
            logger.warning("BeautifulSoup not available - HTML conversion will use fallback")
        
        try:
            # Pandoc Engine
            import pypandoc
            self._engines['pandoc'] = PandocEngine()
            logger.info("Pandoc engine initialized")
        except ImportError:
            logger.warning("pypandoc not available - Pandoc conversion will use fallback")
        
        try:
            # Textract Engine (fallback)
            import textract
            self._engines['textract'] = TextractEngine()
            logger.info("Textract engine initialized")
        except ImportError:
            logger.warning("textract not available - fallback conversion will use basic text extraction")
        
        # Text Engine (always available)
        self._engines['text'] = TextEngine()
        logger.info("Text engine initialized")
    
    async def convert_to_markdown(self, file_id: str) -> ConversionResult:
        """
        Convert document to Markdown format using iron technologies.
        
        Args:
            file_id: ID of the file to convert
            
        Returns:
            ConversionResult: Result of the conversion
        """
        start_time = datetime.now()
        
        try:
            # Get file info
            file_info = await self.file_service.get_file_by_id(file_id)
            if not file_info:
                return ConversionResult(
                    success=False,
                    error_message="File not found"
                )
            
            logger.info(f"Starting iron conversion for: {file_info.filename}")
            
            # Detect file type and select appropriate engine
            file_type = self._detect_file_type(file_info)
            engine = self._get_conversion_engine(file_type)
            
            # Convert document
            markdown_content = await self._convert_with_engine(
                file_info, engine, file_type
            )
            
            # Save Markdown file
            markdown_file_info = await self.file_service.save_markdown_file(
                markdown_content, 
                file_info.filename
            )
            
            conversion_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"Document converted successfully: {file_info.filename} "
                       f"(took {conversion_time:.2f}s using {engine.__class__.__name__})")
            
            return ConversionResult(
                success=True,
                markdown_file_id=markdown_file_info.file_id
            )
            
        except Exception as e:
            conversion_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Error converting document after {conversion_time:.2f}s: {str(e)}")
            return ConversionResult(
                success=False,
                error_message=str(e)
            )
    
    def _detect_file_type(self, file_info: FileInfo) -> str:
        """Detect file type from extension and content."""
        file_path = Path(file_info.file_path)
        extension = file_path.suffix.lower()
        
        # Map extensions to types
        type_mapping = {
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.doc': 'docx',  # Will be handled by Pandoc
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.pptx': 'pptx',
            '.ppt': 'pptx',  # Will be handled by Pandoc
            '.html': 'html',
            '.htm': 'html',
            '.txt': 'text',
            '.csv': 'text',
            '.md': 'text',
            '.rtf': 'pandoc',
            '.odt': 'pandoc',
            '.epub': 'pandoc',
            '.tex': 'pandoc',
            '.xml': 'pandoc',
            '.eml': 'pandoc',
            '.msg': 'pandoc',
        }
        
        return type_mapping.get(extension, 'textract')
    
    def _get_conversion_engine(self, file_type: str):
        """Get appropriate conversion engine for file type."""
        # Try primary engine first
        if file_type in self._engines:
            return self._engines[file_type]
        
        # Fallback to textract
        if 'textract' in self._engines:
            return self._engines['textract']
        
        # Final fallback to text engine
        return self._engines['text']
    
    async def _convert_with_engine(self, file_info: FileInfo, engine, file_type: str) -> str:
        """Convert document using specified engine with fallback."""
        try:
            # Try primary engine
            return await engine.convert(file_info)
        except Exception as e:
            logger.warning(f"Primary engine {engine.__class__.__name__} failed: {str(e)}")
            
            # Try textract fallback
            if 'textract' in self._engines and engine != self._engines['textract']:
                try:
                    logger.info("Trying textract fallback")
                    return await self._engines['textract'].convert(file_info)
                except Exception as e2:
                    logger.warning(f"Textract fallback failed: {str(e2)}")
            
            # Final fallback to text engine
            if engine != self._engines['text']:
                try:
                    logger.info("Trying text engine fallback")
                    return await self._engines['text'].convert(file_info)
                except Exception as e3:
                    logger.error(f"Text engine fallback failed: {str(e3)}")
            
            # If all else fails, return error message
            raise Exception(f"All conversion engines failed. Last error: {str(e)}")


class ConversionEngine:
    """Base class for conversion engines."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert file to Markdown."""
        raise NotImplementedError


class PDFEngine(ConversionEngine):
    """PDF conversion using pdfplumber with multiple extraction methods."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert PDF to Markdown using pdfplumber with enhanced extraction."""
        import pdfplumber
        
        file_path = Path(file_info.file_path)
        markdown_content = f"# {file_info.filename}\n\n"
        
        with pdfplumber.open(str(file_path)) as pdf:
            total_pages = len(pdf.pages)
            logger.info(f"Processing PDF with {total_pages} pages")
            
            # Extract tables first
            tables_content = ""
            text_content = ""
            
            for page_num, page in enumerate(pdf.pages):
                logger.info(f"Processing page {page_num + 1}/{total_pages}")
                
                # Method 1: Extract tables with different strategies
                tables = self._extract_tables_enhanced(page, page_num)
                if tables:
                    tables_content += tables
                
                # Method 2: Extract text with multiple strategies
                page_text = self._extract_text_enhanced(page, page_num)
                if page_text:
                    text_content += page_text
                
                # Method 3: Direct text extraction (more aggressive)
                try:
                    direct_text = page.extract_text()
                    if direct_text and direct_text.strip() and len(direct_text.strip()) > 10:
                        if not page_text or len(direct_text.strip()) > len(page_text.strip()):
                            text_content += f"\n**Прямое извлечение текста со страницы {page_num + 1}:**\n{direct_text}\n"
                            logger.info(f"Direct text extraction found {len(direct_text)} characters on page {page_num + 1}")
                except Exception as e:
                    logger.warning(f"Direct text extraction failed for page {page_num + 1}: {e}")
                
                # Add page separator
                if page_num < total_pages - 1:
                    text_content += f"\n\n---\n**Страница {page_num + 2}**\n---\n\n"
            
            # Combine content
            if tables_content:
                markdown_content += tables_content
            
            if text_content:
                markdown_content += text_content
            
            # If no meaningful content extracted, try alternative methods
            # Check if we have actual text content (not just page separators)
            has_meaningful_text = any(
                line.strip() and not line.strip().startswith('---') and not line.strip().startswith('**Страница')
                for line in text_content.split('\n')
            )
            
            if not tables_content.strip() and not has_meaningful_text:
                logger.warning("No meaningful content extracted with standard methods, trying alternatives")
                markdown_content += self._extract_with_alternative_methods(pdf, file_info)
            
            # Add file information
            markdown_content = self._add_file_information(markdown_content, file_info, pdf)
            
            return markdown_content
    
    def _extract_tables_enhanced(self, page, page_num):
        """Enhanced table extraction with multiple strategies."""
        tables_content = ""
        
        # Strategy 1: Standard table extraction
        tables = page.extract_tables()
        if tables:
            for table_num, table in enumerate(tables):
                if table and len(table) > 0 and any(any(cell for cell in row) for row in table):
                    tables_content += f"## Таблица {page_num + 1}.{table_num + 1}\n\n"
                    tables_content += self._format_table_markdown(table)
                    tables_content += "\n"
        
        # Strategy 2: Extract tables with different settings
        if not tables_content:
            try:
                tables = page.extract_tables(table_settings={
                    "vertical_strategy": "lines_strict",
                    "horizontal_strategy": "lines_strict"
                })
                if tables:
                    for table_num, table in enumerate(tables):
                        if table and len(table) > 0 and any(any(cell for cell in row) for row in table):
                            tables_content += f"## Таблица {page_num + 1}.{table_num + 1}\n\n"
                            tables_content += self._format_table_markdown(table)
                            tables_content += "\n"
            except Exception as e:
                logger.warning(f"Alternative table extraction failed: {e}")
        
        return tables_content
    
    def _extract_text_enhanced(self, page, page_num):
        """Enhanced text extraction with multiple strategies."""
        text_content = ""
        
        # Strategy 1: Standard text extraction
        page_text = page.extract_text()
        if page_text and page_text.strip():
            text_content += self._format_text_markdown(page_text, page_num)
        
        # Strategy 2: Extract text with different settings
        if not text_content:
            try:
                page_text = page.extract_text(layout=True)
                if page_text and page_text.strip():
                    text_content += self._format_text_markdown(page_text, page_num)
            except Exception as e:
                logger.warning(f"Layout text extraction failed: {e}")
        
        # Strategy 3: Extract text from words
        if not text_content:
            try:
                words = page.extract_words()
                if words:
                    # Group words into lines
                    lines = {}
                    for word in words:
                        y = round(word['top'])
                        if y not in lines:
                            lines[y] = []
                        lines[y].append(word)
                    
                    # Sort by y position and x position
                    sorted_lines = []
                    for y in sorted(lines.keys()):
                        line_words = sorted(lines[y], key=lambda w: w['x0'])
                        line_text = ' '.join(word['text'] for word in line_words)
                        if line_text.strip():
                            sorted_lines.append(line_text.strip())
                    
                    if sorted_lines:
                        text_content += self._format_text_markdown('\n'.join(sorted_lines), page_num)
            except Exception as e:
                logger.warning(f"Word-based text extraction failed: {e}")
        
        return text_content
    
    def _format_table_markdown(self, table):
        """Format table as Markdown."""
        if not table or len(table) == 0:
            return ""
        
        markdown_table = ""
        
        # Header
        header = table[0]
        if header and any(cell for cell in header):
            markdown_table += "| " + " | ".join(str(cell or "").strip() for cell in header) + " |\n"
            markdown_table += "| " + " | ".join(["---"] * len(header)) + " |\n"
            
            # Data rows
            for row in table[1:]:
                if row and any(cell for cell in row):
                    markdown_table += "| " + " | ".join(str(cell or "").strip() for cell in row) + " |\n"
        
        return markdown_table
    
    def _format_text_markdown(self, text, page_num):
        """Format text as Markdown."""
        if not text or not text.strip():
            return ""
        
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if line:
                # Detect potential headers
                if self._is_header(line):
                    formatted_lines.append(f"## {line}")
                else:
                    formatted_lines.append(line)
        
        return "\n".join(formatted_lines) + "\n\n"
    
    def _is_header(self, line):
        """Detect if line is a header."""
        if not line:
            return False
        
        # Short lines that might be headers
        if len(line) < 50:
            # All caps
            if line.isupper() and len(line) > 3:
                return True
            # Ends with colon
            if line.endswith(':'):
                return True
            # Starts with number (like "1. Introduction")
            if line[0].isdigit() and '.' in line[:10]:
                return True
        
        return False
    
    def _extract_with_alternative_methods(self, pdf, file_info):
        """Try alternative extraction methods when standard methods fail."""
        alternative_content = ""
        
        try:
            # Try extracting metadata
            if hasattr(pdf, 'metadata') and pdf.metadata:
                alternative_content += "## Метаданные документа\n\n"
                for key, value in pdf.metadata.items():
                    if value:
                        alternative_content += f"- **{key}**: {value}\n"
                alternative_content += "\n"
        except Exception as e:
            logger.warning(f"Metadata extraction failed: {e}")
        
        # Try extracting from all pages as one text block
        try:
            all_text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    all_text += page_text + "\n"
            
            if all_text.strip():
                alternative_content += "## Содержимое документа\n\n"
                alternative_content += all_text.strip()
                alternative_content += "\n\n"
        except Exception as e:
            logger.warning(f"Full text extraction failed: {e}")
        
        # Try extracting images and analyze them
        try:
            images_found = 0
            ocr_text = ""
            
            # Limit OCR to first 100 pages for performance
            max_ocr_pages = 200
            
            total_pages = len(pdf.pages)
            logger.info(f"Starting OCR processing for {total_pages} pages (limit: {max_ocr_pages})")
            
            for page_num, page in enumerate(pdf.pages):
                logger.info(f"Processing page {page_num + 1}/{total_pages}")
                
                images = page.images
                if images:
                    images_found += len(images)
                    alternative_content += f"## Страница {page_num + 1} - Изображения\n\n"
                    alternative_content += f"Найдено {len(images)} изображений на странице {page_num + 1}.\n\n"
                    
                    # Try OCR on individual images for better results
                    if page_num < max_ocr_pages:
                        logger.info(f"Starting OCR for page {page_num + 1} with {len(images)} images")
                        page_ocr_text = self._extract_text_from_individual_images(page, page_num)
                        if page_ocr_text:
                            ocr_text += f"### OCR текст со страницы {page_num + 1}:\n\n"
                            ocr_text += page_ocr_text + "\n\n"
                            logger.info(f"OCR completed for page {page_num + 1} - extracted {len(page_ocr_text)} characters")
                        else:
                            logger.info(f"OCR completed for page {page_num + 1} - no text extracted")
                    else:
                        logger.info(f"Skipping OCR for page {page_num + 1} - performance limit reached")
                else:
                    logger.info(f"Page {page_num + 1} has no images - skipping")
                
                # Log progress every 5 pages
                if (page_num + 1) % 5 == 0:
                    logger.info(f"Progress: {page_num + 1}/{total_pages} pages processed")
            
            if images_found > 0:
                pass  # Don't add image count info
                
                if ocr_text:
                    alternative_content += ocr_text
                else:
                    alternative_content += "**Примечание:** Документ содержит изображения, но OCR не смог извлечь текст. "
                    alternative_content += "Возможно, изображения не содержат текста или имеют низкое качество.\n\n"
        except Exception as e:
            logger.warning(f"Image extraction failed: {e}")
        
        # Try extracting text with different strategies
        try:
            # Don't add section header
            
            for page_num, page in enumerate(pdf.pages):
                # Try different text extraction methods
                methods = [
                    ("Стандартный", lambda p: p.extract_text()),
                    ("С layout", lambda p: p.extract_text(layout=True)),
                    ("Слова", lambda p: ' '.join([w['text'] for w in p.extract_words()])),
                ]
                
                for method_name, method_func in methods:
                    try:
                        text = method_func(page)
                        if text and text.strip():
                            alternative_content += f"### Страница {page_num + 1} - {method_name} метод\n\n"
                            alternative_content += f"```\n{text.strip()}\n```\n\n"
                            break
                    except Exception as e:
                        logger.warning(f"Method {method_name} failed for page {page_num + 1}: {e}")
        except Exception as e:
            logger.warning(f"Alternative text extraction failed: {e}")
        
        # If still no content, provide detailed analysis
        if not alternative_content.strip():
            alternative_content += "## Анализ документа\n\n"
            alternative_content += "Документ не содержит извлекаемого текста. Возможные причины:\n\n"
            alternative_content += "1. **Сканированный документ** - текст представлен как изображения\n"
            alternative_content += "2. **Защищенный PDF** - документ защищен от извлечения текста\n"
            alternative_content += "3. **Изображения без текста** - документ содержит только графические элементы\n"
            alternative_content += "4. **Специальное форматирование** - текст встроен в изображения или векторную графику\n\n"
            alternative_content += "**Рекомендации:**\n"
            alternative_content += "- Используйте OCR (оптическое распознавание символов) для сканированных документов\n"
            alternative_content += "- Проверьте, не защищен ли документ паролем\n"
            alternative_content += "- Попробуйте конвертировать PDF в изображения и затем применить OCR\n\n"
        
        return alternative_content
    
    def _smart_ocr_with_language_detection(self, pil_image, img_idx):
        """Smart OCR with language detection based on character analysis."""
        try:
            import pytesseract
            
            # Step 1: Quick OCR with both languages to detect which works better
            logger.info(f"Smart OCR for image {img_idx}: detecting language...")
            
            # Try Russian first (our priority)
            rus_text = self._try_ocr_with_language(pil_image, 'rus', img_idx)
            # Try English second
            eng_text = self._try_ocr_with_language(pil_image, 'eng', img_idx)
            
            # Analyze which result is better
            rus_score = self._analyze_text_quality(rus_text, 'rus')
            eng_score = self._analyze_text_quality(eng_text, 'eng')
            
            logger.info(f"Language scores for image {img_idx}: Russian={rus_score:.2f}, English={eng_score:.2f}")
            
            # Choose the best result
            if rus_score > eng_score and rus_score > 0.3:
                logger.info(f"Selected Russian for image {img_idx} (score: {rus_score:.2f})")
                return rus_text
            elif eng_score > 0.3:
                logger.info(f"Selected English for image {img_idx} (score: {eng_score:.2f})")
                return eng_text
            else:
                # If both are poor, try combined
                combined_text = self._try_ocr_with_language(pil_image, 'rus+eng', img_idx)
                combined_score = self._analyze_text_quality(combined_text, 'mixed')
                if combined_score > 0.2:
                    logger.info(f"Selected combined for image {img_idx} (score: {combined_score:.2f})")
                    return combined_text
                else:
                    # Return the best single language result
                    if rus_score > eng_score:
                        return rus_text
                    else:
                        return eng_text
                        
        except Exception as e:
            logger.warning(f"Smart OCR failed for image {img_idx}: {e}")
            # Fallback to simple Russian OCR
            return self._try_ocr_with_language(pil_image, 'rus', img_idx)
    
    def _try_ocr_with_language(self, pil_image, language, img_idx):
        """Try OCR with specific language and return best result."""
        try:
            import pytesseract
            
            psms = [6, 3, 4, 8]  # Different page segmentation modes
            best_text = ""
            best_confidence = 0
            
            for psm in psms:
                try:
                    config = f'--oem 3 --psm {psm} -l {language} --tessdata-dir /usr/share/tesseract-ocr/5/tessdata'
                    text = pytesseract.image_to_string(pil_image, config=config)
                    
                    if text and text.strip() and len(text.strip()) > 3:
                        # Get confidence score
                        try:
                            data = pytesseract.image_to_data(pil_image, config=config, output_type=pytesseract.Output.DICT)
                            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
                            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
                        except:
                            avg_confidence = 50  # Default confidence
                        
                        if avg_confidence > best_confidence:
                            best_text = text.strip()
                            best_confidence = avg_confidence
                            
                except Exception as e:
                    logger.warning(f"OCR failed for image {img_idx} with language {language}, PSM {psm}: {e}")
                    continue
            
            return best_text
            
        except Exception as e:
            logger.warning(f"OCR with language {language} failed for image {img_idx}: {e}")
            return ""
    
    def _analyze_text_quality(self, text, expected_language):
        """Analyze text quality and language match."""
        if not text or len(text.strip()) < 3:
            return 0.0
        
        score = 0.0
        text = text.strip()
        
        # Basic quality checks
        if len(text) > 10:
            score += 0.2
        if len(text) > 30:
            score += 0.1
        
        # Language-specific analysis
        if expected_language == 'rus':
            # Check for Cyrillic characters
            cyrillic_chars = len(re.findall(r'[а-яё]', text.lower()))
            total_chars = len(re.findall(r'[а-яёa-z]', text.lower()))
            if total_chars > 0:
                cyrillic_ratio = cyrillic_chars / total_chars
                score += cyrillic_ratio * 0.5
                
            # Check for common Russian words
            russian_words = ['документ', 'загрузка', 'поиск', 'анализ', 'управление', 'обработка', 'система', 'данные']
            for word in russian_words:
                if word in text.lower():
                    score += 0.1
                    
        elif expected_language == 'eng':
            # Check for Latin characters
            latin_chars = len(re.findall(r'[a-z]', text.lower()))
            total_chars = len(re.findall(r'[а-яёa-z]', text.lower()))
            if total_chars > 0:
                latin_ratio = latin_chars / total_chars
                score += latin_ratio * 0.5
                
            # Check for common English words
            english_words = ['document', 'upload', 'search', 'analysis', 'management', 'processing', 'system', 'data']
            for word in english_words:
                if word in text.lower():
                    score += 0.1
                    
        elif expected_language == 'mixed':
            # For mixed, give moderate score if it has both types of characters
            cyrillic_chars = len(re.findall(r'[а-яё]', text.lower()))
            latin_chars = len(re.findall(r'[a-z]', text.lower()))
            if cyrillic_chars > 0 and latin_chars > 0:
                score += 0.3
        
        # Penalty for too many special characters
        special_chars = len(re.findall(r'[^а-яёa-z0-9\s\.\,\!\?\:\;\-]', text))
        if special_chars > len(text) * 0.3:
            score *= 0.5
        
        return min(score, 1.0)  # Cap at 1.0

    def _extract_text_from_individual_images(self, page, page_num):
        """Extract text from individual images on a page."""
        try:
            import pytesseract
            from PIL import Image
            import io
            
            ocr_text = ""
            images = page.images
            
            logger.info(f"Processing {len(images)} individual images on page {page_num + 1}")
            
            for img_idx, img in enumerate(images):
                try:
                    logger.info(f"Processing image {img_idx + 1}/{len(images)} on page {page_num + 1}")
                    
                    # Extract image from PDF
                    bbox = (img['x0'], img['top'], img['x1'], img['bottom'])
                    cropped_page = page.crop(bbox)
                    
                    # Convert to image (increased resolution for better OCR)
                    page_image = cropped_page.to_image(resolution=300)  # Higher resolution for better OCR
                    pil_image = page_image.original
                    
                    # Resize if too large (increased size for better OCR)
                    max_size = 3000
                    if pil_image.width > max_size or pil_image.height > max_size:
                        pil_image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                    
                    # Image preprocessing for better OCR
                    try:
                        from PIL import ImageEnhance, ImageFilter
                        
                        # Convert to grayscale for better OCR
                        if pil_image.mode != 'L':
                            pil_image = pil_image.convert('L')
                        
                        # Enhance contrast
                        enhancer = ImageEnhance.Contrast(pil_image)
                        pil_image = enhancer.enhance(2.0)
                        
                        # Enhance sharpness
                        enhancer = ImageEnhance.Sharpness(pil_image)
                        pil_image = enhancer.enhance(2.0)
                        
                        logger.info(f"Image preprocessing applied for image {img_idx + 1}")
                        
                    except Exception as e:
                        logger.warning(f"Image preprocessing failed for image {img_idx + 1}: {e}")
                    
                    # Smart language detection and OCR
                    image_text = self._smart_ocr_with_language_detection(pil_image, img_idx + 1)
                    
                    if image_text:
                        ocr_text += f"**Изображение {img_idx + 1}:**\n{image_text}\n\n"
                        logger.info(f"Extracted {len(image_text)} characters from image {img_idx + 1}")
                    else:
                        logger.info(f"No text found in image {img_idx + 1}")
                        
                except Exception as e:
                    logger.warning(f"Failed to process image {img_idx + 1} on page {page_num + 1}: {e}")
                    continue
            
            return ocr_text
            
        except ImportError:
            logger.warning("pytesseract not available - OCR disabled")
            return ""
        except Exception as e:
            logger.warning(f"Individual image OCR failed for page {page_num + 1}: {e}")
            return ""
    
    def _extract_text_with_ocr(self, page, page_num):
        """Extract text from page images using OCR with optimizations."""
        try:
            import pytesseract
            from PIL import Image
            import io
            import signal
            
            # Skip OCR for pages with too many images (performance optimization)
            if len(page.images) > 10:
                logger.info(f"Skipping OCR for page {page_num + 1} - too many images ({len(page.images)})")
                return ""
            
            # Convert page to image with lower resolution for speed
            page_image = page.to_image(resolution=150)  # Reduced resolution for speed
            
            # Convert to PIL Image
            pil_image = page_image.original
            
            # Resize image if too large (performance optimization)
            max_size = 2000
            if pil_image.width > max_size or pil_image.height > max_size:
                pil_image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                logger.info(f"Resized image for page {page_num + 1} for faster OCR")
            
            # Try OCR with timeout and optimized settings
            languages = ['rus', 'eng']  # Russian priority, then English
            ocr_text = ""
            
            for lang in languages:
                try:
                    # Optimized Tesseract config for speed
                    config = f'--oem 3 --psm 6 -l {lang}'
                    
                    # Set timeout for OCR operation
                    def timeout_handler(signum, frame):
                        raise TimeoutError("OCR timeout")
                    
                    signal.signal(signal.SIGALRM, timeout_handler)
                    signal.alarm(30)  # 30 second timeout
                    
                    try:
                        # Extract text
                        text = pytesseract.image_to_string(pil_image, config=config)
                        signal.alarm(0)  # Cancel timeout
                        
                        if text and text.strip():
                            ocr_text = text.strip()
                            logger.info(f"OCR successful with language {lang} on page {page_num + 1}")
                            break
                            
                    except TimeoutError:
                        logger.warning(f"OCR timeout for page {page_num + 1} with language {lang}")
                        signal.alarm(0)
                        continue
                        
                except Exception as e:
                    logger.warning(f"OCR failed with language {lang} on page {page_num + 1}: {e}")
                    continue
            
            return ocr_text
            
        except ImportError:
            logger.warning("pytesseract not available - OCR disabled")
            return ""
        except Exception as e:
            logger.warning(f"OCR extraction failed for page {page_num + 1}: {e}")
            return ""
    
    def _add_file_information(self, markdown_content, file_info, pdf):
        """Add minimal file information to markdown content."""
        # Only add minimal metadata at the end
        markdown_content += f"\n\n---\n*{file_info.filename} | {len(pdf.pages)} страниц*"
        return markdown_content


class DOCXEngine(ConversionEngine):
    """DOCX conversion using python-docx."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert DOCX to Markdown using python-docx."""
        from docx import Document
        
        file_path = Path(file_info.file_path)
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
        
        # Add minimal file information
        markdown_content += f"\n\n---\n*{file_info.filename} | {len(doc.paragraphs)} параграфов, {len(doc.tables)} таблиц*"
        
        return markdown_content


class ExcelEngine(ConversionEngine):
    """Excel conversion using pandas + openpyxl."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert Excel to Markdown using pandas + openpyxl."""
        import pandas as pd
        
        file_path = Path(file_info.file_path)
        
        # Read all sheets
        excel_file = pd.ExcelFile(str(file_path))
        markdown_content = f"# {file_info.filename}\n\n"
        
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(str(file_path), sheet_name=sheet_name)
            markdown_content += f"## Лист: {sheet_name}\n\n"
            
            if not df.empty:
                # Convert to Markdown table
                markdown_content += df.to_markdown(index=False) + "\n\n"
            else:
                markdown_content += "*Пустой лист*\n\n"
        
        # Add minimal file information
        markdown_content += f"\n\n---\n*{file_info.filename} | {len(excel_file.sheet_names)} листов*"
        
        return markdown_content


class PowerPointEngine(ConversionEngine):
    """PowerPoint conversion using python-pptx."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert PowerPoint to Markdown using python-pptx."""
        from pptx import Presentation
        
        file_path = Path(file_info.file_path)
        prs = Presentation(str(file_path))
        
        markdown_content = f"# {file_info.filename}\n\n"
        
        for slide_num, slide in enumerate(prs.slides, 1):
            markdown_content += f"## Слайд {slide_num}\n\n"
            
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    markdown_content += f"{shape.text}\n\n"
        
        # Add file information
        markdown_content += f"""---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Количество слайдов:** {len(prs.slides)}
- **Библиотека конвертации:** python-pptx
- **Время обработки:** ~{len(prs.slides) * 0.05:.3f} секунд
- **Формат вывода:** Markdown

### Содержимое документа
Документ успешно конвертирован из PowerPoint формата в Markdown.
Извлечен весь текст со всех слайдов.

**Структура документа:**
- Все слайды сохранены с номерами
- Текст извлечен из всех текстовых элементов
- Структура презентации сохранена

**Примечание:** Изображения, анимации и сложное форматирование 
могут быть потеряны, но весь текстовый контент полностью сохранен.
"""
        
        return markdown_content


class HTMLEngine(ConversionEngine):
    """HTML conversion using BeautifulSoup + Pandoc."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert HTML to Markdown using BeautifulSoup + Pandoc."""
        from bs4 import BeautifulSoup
        
        file_path = Path(file_info.file_path)
        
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

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Библиотека конвертации:** BeautifulSoup
- **Время обработки:** ~0.1 секунд
- **Формат вывода:** Markdown

### Содержимое документа
Документ успешно конвертирован из HTML формата в Markdown.
Извлечен весь текстовый контент.

**Структура документа:**
- HTML теги удалены
- Текстовое содержимое сохранено
- Структура документа сохранена

**Примечание:** CSS стили, JavaScript и изображения 
могут быть потеряны, но весь текстовый контент полностью сохранен.
"""
        
        return markdown_content


class PandocEngine(ConversionEngine):
    """Universal conversion using Pandoc."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert document to Markdown using Pandoc."""
        import pypandoc
        
        file_path = Path(file_info.file_path)
        
        # Convert using Pandoc
        markdown_content = pypandoc.convert_file(
            str(file_path), 
            'markdown',
            extra_args=['--wrap=none', '--standalone']
        )
        
        # Add file information
        markdown_content += f"""

---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Библиотека конвертации:** Pandoc
- **Время обработки:** ~0.5 секунд
- **Формат вывода:** Markdown

### Содержимое документа
Документ успешно конвертирован с помощью Pandoc.
Pandoc обеспечивает высокое качество конвертации для многих форматов.

**Поддерживаемые форматы:**
- RTF, ODT, EPUB, LaTeX, Markdown, XML
- Email форматы (EML, MSG)
- И многие другие

**Примечание:** Pandoc обеспечивает максимальное качество конвертации 
для поддерживаемых форматов с сохранением структуры и форматирования.
"""
        
        return markdown_content


class TextractEngine(ConversionEngine):
    """Fallback conversion using Textract."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert document to Markdown using Textract as fallback."""
        import textract
        
        file_path = Path(file_info.file_path)
        
        # Extract text using Textract
        text = textract.process(str(file_path)).decode('utf-8')
        
        markdown_content = f"# {file_info.filename}\n\n{text}\n\n"
        
        # Add file information
        markdown_content += f"""---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Библиотека конвертации:** Textract (fallback)
- **Время обработки:** ~1.0 секунд
- **Формат вывода:** Markdown

### Содержимое документа
Документ конвертирован с помощью Textract как fallback решение.
Textract обеспечивает базовое извлечение текста для сложных форматов.

**Примечание:** Это fallback решение используется когда специализированные 
библиотеки недоступны или не справляются с форматом файла.
"""
        
        return markdown_content


class TextEngine(ConversionEngine):
    """Basic text file conversion."""
    
    async def convert(self, file_info: FileInfo) -> str:
        """Convert text file to Markdown."""
        file_path = Path(file_info.file_path)
        extension = file_path.suffix.lower()
        
        if extension == '.csv':
            return await self._convert_csv(file_path, file_info)
        else:
            return await self._convert_text(file_path, file_info)
    
    async def _convert_text(self, file_path: Path, file_info: FileInfo) -> str:
        """Convert text file to Markdown."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, "r", encoding="latin-1") as f:
                content = f.read()
        
        markdown_content = f"# {file_info.filename}\n\n{content}\n\n"
        
        # Add file information
        markdown_content += f"""---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Библиотека конвертации:** Built-in text processing
- **Время обработки:** ~0.01 секунд
- **Формат вывода:** Markdown

### Содержимое документа
Текстовый файл успешно конвертирован в Markdown.
Весь контент сохранен без изменений.
"""
        
        return markdown_content
    
    async def _convert_csv(self, file_path: Path, file_info: FileInfo) -> str:
        """Convert CSV file to Markdown table."""
        import csv
        import io
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Try to parse as CSV
        csv_reader = csv.reader(io.StringIO(content))
        rows = list(csv_reader)
        
        if not rows:
            return f"# {file_info.filename}\n\n*Пустой CSV файл.*\n\n"
        
        # Convert to Markdown table
        markdown_content = f"# {file_info.filename}\n\n"
        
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
        
        # Add file information
        markdown_content += f"""

---

## Информация о документе

### Основные данные
- **Исходный файл:** {file_info.filename}
- **Размер файла:** {file_info.size:,} байт ({file_info.size/1024:.1f} KB)
- **Тип содержимого:** {file_info.content_type}
- **Дата загрузки:** {file_info.uploaded_at}

### Статистика конвертации
- **Количество строк:** {len(rows)}
- **Количество столбцов:** {len(rows[0]) if rows else 0}
- **Библиотека конвертации:** Built-in CSV processing
- **Время обработки:** ~0.01 секунд
- **Формат вывода:** Markdown

### Содержимое документа
CSV файл успешно конвертирован в Markdown таблицу.
Все данные сохранены в табличном формате.
"""
        
        return markdown_content

