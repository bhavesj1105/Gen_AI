"""
AI Engine - Main orchestrator for visa application analysis
Coordinates all AI components for end-to-end processing
"""
from typing import Dict, List
import uuid
from datetime import datetime
from .document_processor import document_processor
from .knowledge_base import knowledge_base
from .feature_extractor import feature_extractor
from .scoring_model import scoring_model
from .rationale_generator import rationale_generator


class AIEngine:
    """
    Main AI Rule Engine for visa application analysis
    Orchestrates document processing, feature extraction, scoring, and rationale generation
    """
    
    def __init__(self):
        """Initialize AI Engine with all components"""
        self.doc_processor = document_processor
        self.kb = knowledge_base
        self.feature_extractor = feature_extractor
        self.scoring_model = scoring_model
        self.rationale_gen = rationale_generator
    
    async def analyze_application(self, application_data: Dict, 
                                  document_paths: Dict[str, str]) -> Dict:
        """
        Complete visa application analysis pipeline
        
        Args:
            application_data: Dict with applicant information
            document_paths: Dict mapping document types to file paths
            
        Returns:
            Comprehensive analysis with score, rationale, and recommendations
        """
        analysis_id = str(uuid.uuid4())
        
        # Step 1: Process all documents
        print(f"[{analysis_id}] Processing documents...")
        document_analysis = await self._process_documents(document_paths)
        
        # Step 2: Extract features
        print(f"[{analysis_id}] Extracting features...")
        features = self.feature_extractor.extract_features(
            document_analysis, 
            application_data
        )
        
        # Step 3: Create application summary for RAG
        summary = self._create_application_summary(application_data, features)
        
        # Step 4: Get prediction from scoring model
        print(f"[{analysis_id}] Generating prediction...")
        prediction = self.scoring_model.predict(features)
        
        # Step 5: Generate rationale with policy context
        print(f"[{analysis_id}] Generating rationale...")
        rationale = self.rationale_gen.generate_rationale(
            prediction, 
            features, 
            summary
        )
        
        # Step 6: Compile final result
        result = {
            "analysis_id": analysis_id,
            "timestamp": datetime.utcnow().isoformat(),
            "application_id": application_data.get("id", "unknown"),
            "visa_type": application_data.get("visa_type", "uk_visit"),
            
            # Core prediction
            "confidence_score": prediction["confidence_score"],
            "decision": prediction["decision"],
            "decision_label": rationale["decision_label"],
            
            # Detailed analysis
            "strengths": rationale["strengths"],
            "concerns": rationale["concerns"],
            "improvement_suggestions": rationale["improvement_suggestions"],
            "risk_factors": rationale["risk_factors"],
            "policy_references": rationale["policy_references"],
            
            # Metadata
            "model_type": prediction.get("model_type", "rule_based"),
            "context_quality": rationale.get("context_quality", "MEDIUM"),
            "documents_analyzed": list(document_analysis.keys()),
            "feature_count": len(features)
        }
        
        # Add score breakdown if available
        if "score_breakdown" in prediction:
            result["score_breakdown"] = prediction["score_breakdown"]
        
        print(f"[{analysis_id}] Analysis complete: {prediction['decision']}")
        return result
    
    async def _process_documents(self, document_paths: Dict[str, str]) -> Dict:
        """
        Process all uploaded documents
        Returns analysis for each document type
        """
        document_analysis = {}
        
        for doc_type, file_path in document_paths.items():
            try:
                # Classify document if type not specified
                if doc_type == "unknown":
                    doc_type = self.doc_processor.classify_document(file_path)
                
                # Process based on type
                if doc_type == "bank_statement":
                    analysis = self.doc_processor.analyze_bank_statement(file_path)
                elif doc_type == "salary_slip":
                    analysis = self.doc_processor.analyze_salary_slip(file_path)
                else:
                    # Generic text extraction
                    analysis = self.doc_processor.extract_text_from_pdf(file_path)
                
                document_analysis[doc_type] = analysis
                
            except Exception as e:
                print(f"Error processing {doc_type}: {e}")
                document_analysis[doc_type] = {"error": str(e)}
        
        return document_analysis
    
    def _create_application_summary(self, application_data: Dict, 
                                   features: Dict[str, float]) -> str:
        """Create natural language summary for RAG queries"""
        visa_type = application_data.get("visa_type", "UK tourist visa")
        
        summary_parts = [
            f"Application for {visa_type}.",
            f"Applicant: {application_data.get('full_name', 'Unknown')}.",
        ]
        
        # Financial summary
        balance = features.get("avg_monthly_balance", 0)
        if balance > 0:
            summary_parts.append(f"Average monthly balance: £{balance:.0f}.")
        
        # Employment summary  
        salary = features.get("gross_salary", 0)
        if salary > 0:
            summary_parts.append(f"Annual salary: £{salary:.0f}.")
        
        # Travel history
        prev_visas = features.get("previous_visa_count", 0)
        if prev_visas > 0:
            summary_parts.append(f"Previous visa count: {int(prev_visas)}.")
        
        # Trip details
        duration = features.get("trip_duration_days", 0)
        if duration > 0:
            summary_parts.append(f"Planned trip duration: {int(duration)} days.")
        
        return " ".join(summary_parts)
    
    def ingest_policy_document(self, pdf_path: str, document_name: str) -> Dict:
        """
        Ingest caseworker guidance or policy document into knowledge base
        """
        return self.kb.ingest_caseworker_guidance(pdf_path, document_name)
    
    def ingest_rejection_letter(self, pdf_path: str, letter_id: str, 
                               reason: str = None) -> Dict:
        """
        Ingest rejection letter to learn patterns
        """
        return self.kb.ingest_rejection_letter(pdf_path, letter_id, reason)
    
    def get_knowledge_base_status(self) -> Dict:
        """Get status of knowledge base"""
        return self.kb.get_statistics()
    
    def train_model(self, training_data: List[Dict]) -> Dict:
        """
        Train ML model with historical data
        Each item in training_data should have 'features' and 'approved' (bool)
        """
        if len(training_data) < 10:
            return {
                "status": "error",
                "message": "Insufficient training data (minimum 10 samples required)"
            }
        
        # Extract features and labels
        X = []
        y = []
        for sample in training_data:
            X.append(list(sample["features"].values()))
            y.append(1 if sample["approved"] else 0)
        
        import numpy as np
        X = np.array(X)
        y = np.array(y)
        
        # Train model
        result = self.scoring_model.train(X, y)
        return result
    
    def get_system_status(self) -> Dict:
        """Get overall system status"""
        kb_stats = self.kb.get_statistics()
        
        return {
            "status": "operational",
            "model_type": "ml" if self.scoring_model.is_trained else "rule_based",
            "knowledge_base": kb_stats,
            "version": "1.0.0"
        }


# Singleton instance
ai_engine = AIEngine()
