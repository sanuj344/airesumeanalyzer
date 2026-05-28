import re
import io
import pdfplumber
import PyPDF2
from docx import Document
from typing import Dict, Tuple
from app.utils.logger import setup_logger

logger = setup_logger("parser_service")

# Regex headers for dynamic extraction
SECTION_PATTERNS = {
    "education": re.compile(r"\b(education|academic|studies|university|college|school|credentials)\b", re.IGNORECASE),
    "experience": re.compile(r"\b(experience|employment|work history|professional background|career history|professional experience|work experience)\b", re.IGNORECASE),
    "projects": re.compile(r"\b(projects|personal projects|academic projects|technical projects|key projects|selected projects)\b", re.IGNORECASE),
    "skills": re.compile(r"\b(skills|technical skills|core competencies|expertise|technologies|key skills|skills & expertise)\b", re.IGNORECASE),
    "certifications": re.compile(r"\b(certifications|certificates|licenses|awards|achievements|accreditations)\b", re.IGNORECASE)
}

def clean_text(text: str) -> str:
    """Cleans raw text by normalizing whitespaces and non-ascii characters."""
    if not text:
        return ""
    # Replace non-breaking spaces and tabs with normal space
    text = text.replace("\xa0", " ").replace("\t", " ")
    # Replace multiple newlines or spaces with single ones
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r" +", " ", text)
    return text.strip()

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts raw text from PDF using pdfplumber with PyPDF2 fallback."""
    text_content = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
                else:
                    logger.warning(f"pdfplumber extracted empty text on page {page_num}")
    except Exception as e:
        logger.warning(f"pdfplumber failed: {e}. Falling back to PyPDF2.")
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
        except Exception as fallback_err:
            logger.error(f"PyPDF2 fallback also failed: {fallback_err}")
            raise ValueError("Failed to extract text from PDF. File might be corrupted or image-only.")

    final_text = "\n".join(text_content)
    if not final_text.strip():
        raise ValueError("Extracted text is empty. The PDF might contain scanned images only.")
        
    return clean_text(final_text)

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text from a DOCX file bytes."""
    try:
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs]
        # Include tables content
        table_text = []
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells if cell.text]
                if row_text:
                    table_text.append(" | ".join(row_text))
                    
        full_text = "\n".join(paragraphs + table_text)
        return clean_text(full_text)
    except Exception as e:
        logger.error(f"docx parsing failed: {e}")
        raise ValueError(f"Failed to parse Word document: {e}")

def parse_sections(raw_text: str) -> Dict[str, str]:
    """
    Intelligently splits a resume into structured sections:
    education, experience, projects, skills, certifications.
    """
    sections = {k: "" for k in SECTION_PATTERNS.keys()}
    sections["other"] = ""
    
    # Split text into lines to identify headings
    lines = raw_text.split("\n")
    
    # Track which heading matches where
    matches = []
    for line_idx, line in enumerate(lines):
        # Headings are usually short (under 50 chars) and occupy a single line
        stripped_line = line.strip()
        if len(stripped_line) < 60 and stripped_line:
            # Check if this line matches any section category
            for sec_key, pattern in SECTION_PATTERNS.items():
                if pattern.fullmatch(stripped_line) or (len(stripped_line.split()) <= 4 and pattern.search(stripped_line)):
                    matches.append((line_idx, sec_key, stripped_line))
                    break  # Keep the first matched category for this heading

    # Sort matches by line index
    matches.sort(key=lambda x: x[0])
    
    # Eliminate consecutive duplicate headings for the same section
    filtered_matches = []
    prev_key = None
    for idx, key, text in matches:
        if key != prev_key:
            filtered_matches.append((idx, key, text))
            prev_key = key

    # If no headers detected, fallback to basic line-by-line categorization or chunking
    if not filtered_matches:
        logger.warning("No explicit section headings detected. Splitting fallback.")
        # Place entire text into generic sections based on keyword counts
        sections["experience"] = raw_text
        return sections

    # Slice the lines array into corresponding sections
    for idx, (line_idx, sec_key, _) in enumerate(filtered_matches):
        start_line = line_idx + 1
        end_line = len(lines) if idx == len(filtered_matches) - 1 else filtered_matches[idx + 1][0]
        
        section_content = "\n".join(lines[start_line:end_line]).strip()
        # Accumulate if section is somehow detected multiple times
        if sections.get(sec_key):
            sections[sec_key] += "\n\n" + section_content
        else:
            sections[sec_key] = section_content

    # The prefix text before the first section is usually personal details / summary
    if filtered_matches:
        first_sec_idx = filtered_matches[0][0]
        prefix_text = "\n".join(lines[0:first_sec_idx]).strip()
        if prefix_text:
            sections["summary"] = prefix_text

    # Clean up empty strings or other
    return {k: v for k, v in sections.items() if v}
