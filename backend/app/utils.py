# Utility functions
from datetime import datetime, timedelta
from typing import Optional


def generate_unique_filename(original_filename: str, user_id: int) -> str:
    """Generate unique filename for uploaded documents"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    extension = original_filename.split('.')[-1] if '.' in original_filename else 'pdf'
    return f"user_{user_id}/{timestamp}_{original_filename}"


def calculate_date_difference(date1: datetime, date2: datetime) -> int:
    """Calculate difference between two dates in days"""
    return abs((date2 - date1).days)


def is_valid_passport_expiry(expiry_date: datetime) -> bool:
    """Check if passport is valid for at least 6 months"""
    six_months_later = datetime.utcnow() + timedelta(days=180)
    return expiry_date > six_months_later


def format_currency(amount: float, currency: str = "GBP") -> str:
    """Format currency amount"""
    symbols = {"GBP": "£", "USD": "$", "EUR": "€"}
    symbol = symbols.get(currency, currency)
    return f"{symbol}{amount:,.2f}"
