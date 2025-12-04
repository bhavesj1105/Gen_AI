"""
Document Processor - OCR and Text Extraction
Handles PDF parsing, OCR, and text extraction from uploaded documents
"""
import io
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import fitz  # PyMuPDF
import pdfplumber
from paddleocr import PaddleOCR
from PIL import Image
import numpy as np


class DocumentProcessor:
    """Process various document types for visa applications"""
    
    def __init__(self):
        """Initialize OCR and processing tools"""
        self.ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
    
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[str, any]:
        """
        Extract text from PDF using multiple methods
        Returns: dict with text, pages, and metadata
        """
        result = {
            "text": "",
            "pages": [],
            "metadata": {},
            "extraction_method": "text"
        }
        
        try:
            # Method 1: Try direct text extraction (faster)
            with fitz.open(pdf_path) as doc:
                result["metadata"] = {
                    "page_count": len(doc),
                    "author": doc.metadata.get("author", ""),
                    "title": doc.metadata.get("title", "")
                }
                
                full_text = ""
                for page_num, page in enumerate(doc):
                    page_text = page.get_text()
                    full_text += page_text
                    result["pages"].append({
                        "page_number": page_num + 1,
                        "text": page_text
                    })
                
                result["text"] = full_text
                
                # If very little text extracted, use OCR
                if len(full_text.strip()) < 100:
                    result = self._ocr_pdf(pdf_path)
                    result["extraction_method"] = "ocr"
        
        except Exception as e:
            # Fallback to OCR
            result = self._ocr_pdf(pdf_path)
            result["extraction_method"] = "ocr_fallback"
            result["error"] = str(e)
        
        return result
    
    def _ocr_pdf(self, pdf_path: str) -> Dict[str, any]:
        """Use OCR to extract text from scanned PDFs"""
        result = {
            "text": "",
            "pages": [],
            "metadata": {}
        }
        
        with fitz.open(pdf_path) as doc:
            result["metadata"]["page_count"] = len(doc)
            
            for page_num, page in enumerate(doc):
                # Convert page to image
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
                img_data = pix.tobytes("png")
                
                # Perform OCR
                ocr_result = self.ocr.ocr(img_data, cls=True)
                
                page_text = ""
                if ocr_result and ocr_result[0]:
                    for line in ocr_result[0]:
                        page_text += line[1][0] + "\n"
                
                result["text"] += page_text
                result["pages"].append({
                    "page_number": page_num + 1,
                    "text": page_text
                })
        
        return result
    
    def extract_tables_from_pdf(self, pdf_path: str) -> List[Dict]:
        """Extract tables from PDF (bank statements, etc.)"""
        tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    for table_idx, table in enumerate(page_tables):
                        tables.append({
                            "page": page_num + 1,
                            "table_index": table_idx,
                            "data": table,
                            "rows": len(table),
                            "columns": len(table[0]) if table else 0
                        })
        except Exception as e:
            print(f"Table extraction error: {e}")
        
        return tables
    
    def analyze_bank_statement(self, pdf_path: str) -> Dict[str, any]:
        """
        Analyze bank statement and extract financial metrics
        """
        text_data = self.extract_text_from_pdf(pdf_path)
        tables = self.extract_tables_from_pdf(pdf_path)
        
        analysis = {
            "account_holder": self._extract_account_holder(text_data["text"]),
            "account_number": self._extract_account_number(text_data["text"]),
            "statement_period": self._extract_statement_period(text_data["text"]),
            "transactions": [],
            "financial_metrics": {}
        }
        
        # Extract transactions from tables
        if tables:
            analysis["transactions"] = self._parse_transactions(tables)
        
        # Calculate financial metrics
        if analysis["transactions"]:
            analysis["financial_metrics"] = self._calculate_financial_metrics(
                analysis["transactions"]
            )
        
        return analysis
    
    def _extract_account_holder(self, text: str) -> Optional[str]:
        """Extract account holder name"""
        patterns = [
            r"Account Holder[:\s]+([A-Z][a-zA-Z\s]+)",
            r"Name[:\s]+([A-Z][a-zA-Z\s]+)",
            r"Customer Name[:\s]+([A-Z][a-zA-Z\s]+)"
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_account_number(self, text: str) -> Optional[str]:
        """Extract account number"""
        pattern = r"Account Number[:\s]+([0-9X*]+)"
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else None
    
    def _extract_statement_period(self, text: str) -> Dict[str, Optional[str]]:
        """Extract statement period dates"""
        date_pattern = r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
        dates = re.findall(date_pattern, text)
        
        return {
            "start_date": dates[0] if len(dates) > 0 else None,
            "end_date": dates[-1] if len(dates) > 1 else None
        }
    
    def _parse_transactions(self, tables: List[Dict]) -> List[Dict]:
        """Parse transactions from bank statement tables"""
        transactions = []
        
        for table_data in tables:
            table = table_data["data"]
            if not table or len(table) < 2:
                continue
            
            # Try to identify columns (date, description, debit, credit, balance)
            for row in table[1:]:  # Skip header
                if len(row) >= 3:
                    transaction = {
                        "date": row[0] if row[0] else "",
                        "description": row[1] if len(row) > 1 else "",
                        "amount": self._extract_amount(row)
                    }
                    transactions.append(transaction)
        
        return transactions
    
    def _extract_amount(self, row: List[str]) -> float:
        """Extract monetary amount from table row"""
        for cell in row:
            if cell:
                # Remove currency symbols and commas
                amount_str = re.sub(r'[£$€,\s]', '', str(cell))
                try:
                    return float(amount_str)
                except ValueError:
                    continue
        return 0.0
    
    def _calculate_financial_metrics(self, transactions: List[Dict]) -> Dict[str, any]:
        """Calculate financial health metrics"""
        amounts = [t["amount"] for t in transactions if t["amount"] != 0]
        
        if not amounts:
            return {}
        
        credits = [a for a in amounts if a > 0]
        debits = [abs(a) for a in amounts if a < 0]
        
        return {
            "total_credits": sum(credits),
            "total_debits": sum(debits),
            "average_credit": sum(credits) / len(credits) if credits else 0,
            "average_debit": sum(debits) / len(debits) if debits else 0,
            "transaction_count": len(transactions),
            "net_flow": sum(amounts),
            "largest_credit": max(credits) if credits else 0,
            "largest_debit": max(debits) if debits else 0
        }
    
    def analyze_salary_slip(self, pdf_path: str) -> Dict[str, any]:
        """
        Analyze salary slip and extract employment/income data
        """
        text_data = self.extract_text_from_pdf(pdf_path)
        text = text_data["text"]
        
        analysis = {
            "employee_name": self._extract_field(text, r"Employee Name[:\s]+([A-Z][a-zA-Z\s]+)"),
            "employer": self._extract_field(text, r"Employer[:\s]+([A-Z][a-zA-Z\s&.]+)"),
            "employee_id": self._extract_field(text, r"Employee ID[:\s]+([A-Z0-9]+)"),
            "pay_period": self._extract_field(text, r"Pay Period[:\s]+([A-Za-z0-9\s/-]+)"),
            "gross_salary": self._extract_salary(text, "Gross"),
            "net_salary": self._extract_salary(text, "Net"),
            "deductions": {},
            "year_to_date": {}
        }
        
        return analysis
    
    def _extract_field(self, text: str, pattern: str) -> Optional[str]:
        """Generic field extraction"""
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else None
    
    def _extract_salary(self, text: str, salary_type: str) -> Optional[float]:
        """Extract salary amount"""
        pattern = rf"{salary_type}\s*Salary[:\s]+[£$€]?\s*([0-9,]+\.?\d*)"
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        return None
    
    def classify_document(self, pdf_path: str) -> str:
        """
        Classify document type based on content
        Returns: bank_statement, salary_slip, passport, letter, etc.
        """
        text_data = self.extract_text_from_pdf(pdf_path)
        text = text_data["text"].lower()
        
        keywords = {
            "bank_statement": ["account statement", "transaction", "balance", "bank"],
            "salary_slip": ["salary", "payslip", "gross pay", "net pay", "employer"],
            "passport": ["passport", "nationality", "date of birth", "place of birth"],
            "employment_letter": ["employment", "employed", "position", "annual salary"],
            "tax_document": ["tax return", "hmrc", "irs", "income tax"],
            "travel_itinerary": ["flight", "booking", "itinerary", "departure", "arrival"]
        }
        
        scores = {}
        for doc_type, words in keywords.items():
            score = sum(1 for word in words if word in text)
            scores[doc_type] = score
        
        if not scores or max(scores.values()) == 0:
            return "unknown"
        
        return max(scores, key=scores.get)


# Singleton instance
document_processor = DocumentProcessor()
