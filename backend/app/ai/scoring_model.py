"""
Scoring Model - ML-based visa approval prediction
Combines rule-based and ML approaches for scoring
"""
import os
import pickle
from typing import Dict, List, Tuple
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
import joblib


class ScoringModel:
    """
    ML model for visa approval prediction
    Initially rule-based, can be trained with historical data
    """
    
    def __init__(self, model_dir: str = "app/ai/models"):
        """Initialize scoring model"""
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.model = None
        self.scaler = None
        self.is_trained = False
        
        # Load model if exists
        self._load_model()
        
        # If no trained model, use rule-based system
        if not self.is_trained:
            self._initialize_rule_based_system()
    
    def predict(self, features: Dict[str, float]) -> Dict:
        """
        Predict visa approval probability
        Returns confidence score and decision
        """
        if self.is_trained and self.model:
            return self._ml_prediction(features)
        else:
            return self._rule_based_prediction(features)
    
    def _ml_prediction(self, features: Dict[str, float]) -> Dict:
        """Use trained ML model for prediction"""
        feature_vector = self._dict_to_vector(features)
        scaled_features = self.scaler.transform([feature_vector])
        
        # Get probability scores
        proba = self.model.predict_proba(scaled_features)[0]
        confidence_score = float(proba[1])  # Probability of approval
        
        decision = self._score_to_decision(confidence_score)
        
        return {
            "confidence_score": confidence_score,
            "decision": decision,
            "model_type": "ml",
            "approval_probability": confidence_score,
            "rejection_probability": float(proba[0])
        }
    
    def _rule_based_prediction(self, features: Dict[str, float]) -> Dict:
        """
        Rule-based scoring system
        Used when ML model is not trained yet
        """
        score = 0.0
        max_score = 0.0
        breakdown = {}
        
        # Financial health (40% weight)
        financial_score = self._score_financial_health(features)
        score += financial_score * 0.4
        max_score += 0.4
        breakdown["financial_health"] = financial_score
        
        # Employment stability (25% weight)
        employment_score = self._score_employment(features)
        score += employment_score * 0.25
        max_score += 0.25
        breakdown["employment_stability"] = employment_score
        
        # Travel history (15% weight)
        travel_score = self._score_travel_history(features)
        score += travel_score * 0.15
        max_score += 0.15
        breakdown["travel_history"] = travel_score
        
        # Document quality (10% weight)
        doc_score = self._score_document_quality(features)
        score += doc_score * 0.10
        max_score += 0.10
        breakdown["document_quality"] = doc_score
        
        # Application profile (10% weight)
        profile_score = self._score_profile(features)
        score += profile_score * 0.10
        max_score += 0.10
        breakdown["profile_completeness"] = profile_score
        
        confidence_score = score / max_score if max_score > 0 else 0.5
        decision = self._score_to_decision(confidence_score)
        
        return {
            "confidence_score": confidence_score,
            "decision": decision,
            "model_type": "rule_based",
            "score_breakdown": breakdown
        }
    
    def _score_financial_health(self, features: Dict[str, float]) -> float:
        """Score financial health (0-1)"""
        score = 0.0
        
        # Check sufficient funds (≥£3000 for tourist visa)
        avg_balance = features.get("avg_monthly_balance", 0)
        if avg_balance >= 3000:
            score += 0.4
        elif avg_balance >= 2000:
            score += 0.25
        elif avg_balance >= 1000:
            score += 0.1
        
        # Credit/debit ratio
        ratio = features.get("credit_debit_ratio", 0)
        if ratio >= 1.2:
            score += 0.3
        elif ratio >= 1.0:
            score += 0.2
        
        # Regular income
        if features.get("transaction_count", 0) >= 30:
            score += 0.15
        
        # No irregular deposits
        if features.get("irregular_deposits", 0) == 0:
            score += 0.1
        
        # Low overdraft risk
        if features.get("overdraft_risk", 0) < 0.2:
            score += 0.05
        
        return min(1.0, score)
    
    def _score_employment(self, features: Dict[str, float]) -> float:
        """Score employment stability"""
        score = 0.0
        
        # Has salary documentation
        if features.get("has_employer", 0) > 0:
            score += 0.3
        
        # Adequate salary (≥£20k for UK)
        salary = features.get("gross_salary", 0)
        if salary >= 20000:
            score += 0.4
        elif salary >= 15000:
            score += 0.25
        elif salary >= 10000:
            score += 0.1
        
        # Has employee ID
        if features.get("has_employee_id", 0) > 0:
            score += 0.15
        
        # Reasonable deductions
        deduction_ratio = features.get("deduction_ratio", 0)
        if 0.15 <= deduction_ratio <= 0.35:
            score += 0.15
        
        return min(1.0, score)
    
    def _score_travel_history(self, features: Dict[str, float]) -> float:
        """Score travel history"""
        score = 0.0
        
        # Previous visas
        prev_visas = features.get("previous_visa_count", 0)
        if prev_visas >= 3:
            score += 0.5
        elif prev_visas >= 1:
            score += 0.3
        
        # Previous UK visit
        if features.get("previous_uk_visit", 0) > 0:
            score += 0.3
        
        # Reasonable trip duration (7-30 days typical for tourist)
        duration = features.get("trip_duration_days", 0)
        if 7 <= duration <= 30:
            score += 0.2
        elif duration > 0:
            score += 0.1
        
        return min(1.0, score)
    
    def _score_document_quality(self, features: Dict[str, float]) -> float:
        """Score document quality and completeness"""
        score = 0.0
        
        # Number of documents
        num_docs = features.get("num_documents_provided", 0)
        score += min(0.3, num_docs * 0.1)
        
        # Required documents
        if features.get("has_bank_statement", 0) > 0:
            score += 0.25
        if features.get("has_salary_slip", 0) > 0:
            score += 0.2
        if features.get("has_employment_letter", 0) > 0:
            score += 0.15
        
        # Document clarity
        clarity = features.get("avg_doc_clarity", 0)
        score += clarity * 0.1
        
        return min(1.0, score)
    
    def _score_profile(self, features: Dict[str, float]) -> float:
        """Score application profile completeness"""
        completeness = features.get("profile_completeness", 0)
        
        # Advance booking
        advance_days = features.get("advance_booking_days", 0)
        planning_score = 0.0
        if 30 <= advance_days <= 90:
            planning_score = 0.3
        elif advance_days > 0:
            planning_score = 0.15
        
        return (completeness * 0.7) + planning_score
    
    def _score_to_decision(self, score: float) -> str:
        """Convert confidence score to decision category"""
        if score >= 0.75:
            return "LIKELY_APPROVED"
        elif score >= 0.55:
            return "MODERATE"
        elif score >= 0.35:
            return "AT_RISK"
        else:
            return "LIKELY_REJECTED"
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> Dict:
        """
        Train ML model with historical data
        X_train: feature matrix
        y_train: binary labels (0=rejected, 1=approved)
        """
        # Initialize and train scaler
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X_train)
        
        # Train gradient boosting classifier
        self.model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        
        self.model.fit(X_scaled, y_train)
        self.is_trained = True
        
        # Save model
        self._save_model()
        
        # Calculate training metrics
        train_score = self.model.score(X_scaled, y_train)
        
        return {
            "status": "success",
            "train_accuracy": train_score,
            "model_type": "GradientBoosting"
        }
    
    def _load_model(self):
        """Load trained model from disk"""
        model_path = self.model_dir / "visa_classifier.pkl"
        scaler_path = self.model_dir / "feature_scaler.pkl"
        
        if model_path.exists() and scaler_path.exists():
            try:
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                self.is_trained = True
                print("Loaded trained ML model")
            except Exception as e:
                print(f"Failed to load model: {e}")
                self.is_trained = False
    
    def _save_model(self):
        """Save trained model to disk"""
        model_path = self.model_dir / "visa_classifier.pkl"
        scaler_path = self.model_dir / "feature_scaler.pkl"
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.scaler, scaler_path)
        print(f"Model saved to {model_path}")
    
    def _dict_to_vector(self, features: Dict[str, float]) -> np.ndarray:
        """Convert feature dict to vector for ML model"""
        # Fixed feature order
        feature_names = sorted(features.keys())
        return np.array([features.get(name, 0.0) for name in feature_names])
    
    def _initialize_rule_based_system(self):
        """Initialize rule-based scoring weights"""
        print("Using rule-based scoring system (no trained model found)")
        self.rule_weights = {
            "financial_health": 0.40,
            "employment_stability": 0.25,
            "travel_history": 0.15,
            "document_quality": 0.10,
            "profile_completeness": 0.10
        }


# Singleton instance
scoring_model = ScoringModel()
