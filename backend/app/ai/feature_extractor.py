"""
Feature Extractor - Extract ML features from documents
Converts document analysis into structured features for ML model
"""
from typing import Dict, List
import re
from datetime import datetime, timedelta
import numpy as np


class FeatureExtractor:
    """Extract features from applicant documents for ML scoring"""
    
    def __init__(self):
        self.feature_names = []
    
    def extract_features(self, document_analysis: Dict, 
                        application_data: Dict) -> Dict[str, float]:
        """
        Extract comprehensive feature set from documents
        """
        features = {}
        
        # Financial features
        if "bank_statement" in document_analysis:
            features.update(self._extract_financial_features(
                document_analysis["bank_statement"]
            ))
        
        # Employment features
        if "salary_slip" in document_analysis:
            features.update(self._extract_employment_features(
                document_analysis["salary_slip"]
            ))
        
        # Application metadata features
        features.update(self._extract_application_features(application_data))
        
        # Document quality features
        features.update(self._extract_document_quality_features(document_analysis))
        
        return features
    
    def _extract_financial_features(self, bank_analysis: Dict) -> Dict[str, float]:
        """Extract financial health indicators"""
        metrics = bank_analysis.get("financial_metrics", {})
        
        features = {
            # Balance features
            "avg_monthly_balance": self._safe_divide(
                metrics.get("total_credits", 0) - metrics.get("total_debits", 0),
                6  # assuming 6 months
            ),
            "total_credits": metrics.get("total_credits", 0),
            "total_debits": metrics.get("total_debits", 0),
            "net_flow": metrics.get("net_flow", 0),
            
            # Transaction patterns
            "transaction_count": metrics.get("transaction_count", 0),
            "avg_credit_amount": metrics.get("average_credit", 0),
            "avg_debit_amount": metrics.get("average_debit", 0),
            
            # Financial stability indicators
            "credit_debit_ratio": self._safe_divide(
                metrics.get("total_credits", 0),
                metrics.get("total_debits", 1)
            ),
            "largest_credit": metrics.get("largest_credit", 0),
            "largest_debit": metrics.get("largest_debit", 0),
            
            # Risk indicators
            "irregular_deposits": self._detect_irregular_deposits(metrics),
            "overdraft_risk": self._calculate_overdraft_risk(metrics)
        }
        
        return features
    
    def _extract_employment_features(self, salary_analysis: Dict) -> Dict[str, float]:
        """Extract employment stability features"""
        features = {
            "gross_salary": salary_analysis.get("gross_salary", 0) or 0,
            "net_salary": salary_analysis.get("net_salary", 0) or 0,
            "has_employer": 1.0 if salary_analysis.get("employer") else 0.0,
            "has_employee_id": 1.0 if salary_analysis.get("employee_id") else 0.0,
            
            # Calculate deduction ratio
            "deduction_ratio": self._safe_divide(
                (salary_analysis.get("gross_salary", 0) or 0) - 
                (salary_analysis.get("net_salary", 0) or 0),
                salary_analysis.get("gross_salary", 1) or 1
            )
        }
        
        return features
    
    def _extract_application_features(self, application_data: Dict) -> Dict[str, float]:
        """Extract features from application metadata"""
        features = {
            # Travel history
            "previous_visa_count": len(application_data.get("previous_visas", [])),
            "previous_uk_visit": 1.0 if self._has_uk_history(application_data) else 0.0,
            
            # Trip details
            "trip_duration_days": self._calculate_trip_duration(application_data),
            "advance_booking_days": self._calculate_advance_booking(application_data),
            
            # Profile completeness
            "profile_completeness": self._calculate_profile_completeness(application_data)
        }
        
        return features
    
    def _extract_document_quality_features(self, document_analysis: Dict) -> Dict[str, float]:
        """Assess quality and completeness of documents"""
        features = {
            "num_documents_provided": len(document_analysis),
            "has_bank_statement": 1.0 if "bank_statement" in document_analysis else 0.0,
            "has_salary_slip": 1.0 if "salary_slip" in document_analysis else 0.0,
            "has_employment_letter": 1.0 if "employment_letter" in document_analysis else 0.0,
            "has_travel_itinerary": 1.0 if "travel_itinerary" in document_analysis else 0.0,
            
            # Document clarity (OCR quality indicator)
            "avg_doc_clarity": self._assess_document_clarity(document_analysis)
        }
        
        return features
    
    def _safe_divide(self, numerator: float, denominator: float) -> float:
        """Safe division avoiding divide by zero"""
        if denominator == 0:
            return 0.0
        return numerator / denominator
    
    def _detect_irregular_deposits(self, metrics: Dict) -> float:
        """Detect irregular deposit patterns (potential red flag)"""
        avg_credit = metrics.get("average_credit", 0)
        largest_credit = metrics.get("largest_credit", 0)
        
        if avg_credit == 0:
            return 0.0
        
        # If largest deposit is >3x average, flag as irregular
        ratio = largest_credit / avg_credit
        return 1.0 if ratio > 3.0 else 0.0
    
    def _calculate_overdraft_risk(self, metrics: Dict) -> float:
        """Calculate overdraft/insufficient funds risk"""
        net_flow = metrics.get("net_flow", 0)
        total_debits = metrics.get("total_debits", 1)
        
        if total_debits == 0:
            return 0.0
        
        # Risk is higher if net flow is negative relative to debits
        risk_score = abs(min(0, net_flow)) / total_debits
        return min(1.0, risk_score)
    
    def _has_uk_history(self, application_data: Dict) -> bool:
        """Check if applicant has previous UK visit history"""
        previous_visas = application_data.get("previous_visas", [])
        return any("uk" in visa.get("country", "").lower() for visa in previous_visas)
    
    def _calculate_trip_duration(self, application_data: Dict) -> float:
        """Calculate planned trip duration in days"""
        trip_data = application_data.get("trip_details", {})
        start = trip_data.get("start_date")
        end = trip_data.get("end_date")
        
        if start and end:
            try:
                start_dt = datetime.fromisoformat(start)
                end_dt = datetime.fromisoformat(end)
                return (end_dt - start_dt).days
            except:
                pass
        
        return 0.0
    
    def _calculate_advance_booking(self, application_data: Dict) -> float:
        """Calculate how far in advance the trip is booked"""
        trip_data = application_data.get("trip_details", {})
        start = trip_data.get("start_date")
        
        if start:
            try:
                start_dt = datetime.fromisoformat(start)
                days_advance = (start_dt - datetime.now()).days
                return max(0, days_advance)
            except:
                pass
        
        return 0.0
    
    def _calculate_profile_completeness(self, application_data: Dict) -> float:
        """Calculate how complete the application profile is"""
        required_fields = [
            "full_name", "date_of_birth", "passport_number",
            "address", "phone", "email", "occupation"
        ]
        
        completed = sum(1 for field in required_fields 
                       if application_data.get(field))
        
        return completed / len(required_fields)
    
    def _assess_document_clarity(self, document_analysis: Dict) -> float:
        """Assess average document clarity/quality"""
        clarity_scores = []
        
        for doc_type, analysis in document_analysis.items():
            if isinstance(analysis, dict):
                # Check if OCR was used (indicator of scan quality)
                method = analysis.get("extraction_method", "")
                if "text" in method:
                    clarity_scores.append(1.0)  # Native text = high quality
                elif "ocr" in method:
                    clarity_scores.append(0.7)  # OCR = medium quality
        
        return np.mean(clarity_scores) if clarity_scores else 0.5
    
    def get_feature_names(self) -> List[str]:
        """Get list of all feature names"""
        # Generate a sample to get feature names
        sample_analysis = {
            "bank_statement": {"financial_metrics": {}},
            "salary_slip": {}
        }
        sample_data = {}
        
        features = self.extract_features(sample_analysis, sample_data)
        return list(features.keys())


# Singleton instance
feature_extractor = FeatureExtractor()
