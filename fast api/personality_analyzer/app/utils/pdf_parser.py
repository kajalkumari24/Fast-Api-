"""
PDF Parser Utility
Extracts text from PDF files
"""
import os
from typing import Optional
from PyPDF2 import PdfReader
from fastapi import UploadFile, HTTPException


async def extract_text_from_pdf(file: UploadFile) -> str:
    """
    Extract text from uploaded PDF file
    
    Args:
        file: FastAPI UploadFile object
        
    Returns:
        Extracted text as string
        
    Raises:
        HTTPException: If file is not a PDF or extraction fails
    """
    # Validate file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="File must be a PDF"
        )
    
    # Read file content
    try:
        contents = await file.read()
        
        # Save to temporary file for PyPDF2
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(contents)
            tmp_path = tmp_file.name
        
        # Extract text
        text = ""
        try:
            reader = PdfReader(tmp_path)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        finally:
            # Clean up temp file
            os.unlink(tmp_path)
        
        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from PDF. The file might be image-based."
            )
        
        return text
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error extracting text from PDF: {str(e)}"
        )


def extract_text_from_file_path(file_path: str) -> str:
    """
    Extract text from a PDF file given its path
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text as string
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    
    return text


def get_pdf_info(file: UploadFile) -> dict:
    """
    Get basic information about a PDF file
    
    Returns:
        Dictionary with page count, file size, etc.
    """
    import tempfile
    
    try:
        contents = file.file.read()
        file_size = len(contents)
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(contents)
            tmp_path = tmp_file.name
        
        reader = PdfReader(tmp_path)
        info = {
            'page_count': len(reader.pages),
            'file_size': file_size,
        }
        
        # Try to get metadata
        if reader.metadata:
            info['title'] = reader.metadata.get('/Title', '')
            info['author'] = reader.metadata.get('/Author', '')
        
        os.unlink(tmp_path)
        return info
        
    except Exception as e:
        return {'error': str(e)}
