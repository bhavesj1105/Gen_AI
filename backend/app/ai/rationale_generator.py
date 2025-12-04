"""
Rationale Generator - Generate explainable decisions
Uses RAG to provide policy-backed explanations
"""
from typing import Dict, List
from .knowledge_base import knowledge_base


class RationaleGenerator:
    """Generate human-readable rationale for visa decisions"""
    
    def __init__(self):
        self.kb = knowledge_base
    
    def generate_rationale(self, prediction: Dict, features: Dict[str, float],
                          application_summary: str) -> Dict:
        """
        Generate comprehensive rationale for the decision
        Includes strengths, concerns, policy references, and improvements
        """
        score = prediction["confidence_score"]
        decision = prediction["decision"]
        
        # Analyze strengths and weaknesses
        strengths = self._identify_strengths(features, prediction)
        concerns = self._identify_concerns(features, prediction)
        
        # Get relevant policy context
        context = self.kb.get_relevant_context(application_summary)
        
        # Generate improvement suggestions
        improvements = self._generate_improvements(concerns, features, context)
        
        # Assess risk factors
        risk_factors = self._assess_risk_factors(features)
        
        # Extract policy references
        policy_refs = self._extract_policy_references(context)
        
        return {
            "confidence_score": score,
            "decision": decision,
            "decision_label": self._get_decision_label(decision),
            "strengths": strengths,
            "concerns": concerns,
            "improvement_suggestions": improvements,
            "risk_factors": risk_factors,
            "policy_references": policy_refs,
            "context_quality": context.get("context_quality", "MEDIUM")
        }
    
    def _identify_strengths(self, features: Dict[str, float], 
                           prediction: Dict) -> List[str]:
        """Identify positive aspects of the application"""
        strengths = []
        
        # Financial strengths
        if features.get("avg_monthly_balance", 0) >= 3000:
            strengths.append(
                f"Strong financial position with average balance of £{features['avg_monthly_balance']:.0f}"
            )
        
        if features.get("credit_debit_ratio", 0) >= 1.2:
            strengths.append(
                "Healthy income-to-expense ratio demonstrating financial stability"
            )
        
        if features.get("irregular_deposits", 0) == 0:
            strengths.append(
                "Regular and consistent transaction patterns in bank statements"
            )
        
        # Employment strengths
        salary = features.get("gross_salary", 0)
        if salary >= 20000:
            strengths.append(
                f"Stable employment with gross salary of £{salary:,.0f} per annum"
            )
        
        if features.get("has_employer", 0) and features.get("has_employee_id", 0):
            strengths.append(
                "Verified employment with documented employer details"
            )
        
        # Travel history strengths
        if features.get("previous_visa_count", 0) >= 2:
            strengths.append(
                f"Positive travel history with {int(features['previous_visa_count'])} previous visas"
            )
        
        if features.get("previous_uk_visit", 0) > 0:
            strengths.append(
                "Previous compliance demonstrated through prior UK visit(s)"
            )
        
        # Document strengths
        doc_count = features.get("num_documents_provided", 0)
        if doc_count >= 4:
            strengths.append(
                f"Comprehensive documentation provided ({int(doc_count)} documents)"
            )
        
        if features.get("profile_completeness", 0) >= 0.9:
            strengths.append(
                "Complete and well-prepared application profile"
            )
        
        # Trip planning
        advance_days = features.get("advance_booking_days", 0)
        if 30 <= advance_days <= 90:
            strengths.append(
                f"Well-planned trip with {int(advance_days)} days advance booking"
            )
        
        return strengths if strengths else ["Application meets basic requirements"]
    
    def _identify_concerns(self, features: Dict[str, float],
                          prediction: Dict) -> List[str]:
        """Identify potential concerns or red flags"""
        concerns = []
        
        # Financial concerns
        if features.get("avg_monthly_balance", 0) < 2000:
            concerns.append(
                "Average monthly balance below recommended threshold (£3000 for tourist visa)"
            )
        
        if features.get("irregular_deposits", 0) > 0:
            concerns.append(
                "Irregular deposit patterns detected - may require additional explanation"
            )
        
        if features.get("overdraft_risk", 0) > 0.3:
            concerns.append(
                "Bank statements show potential overdraft risk or insufficient funds"
            )
        
        if features.get("credit_debit_ratio", 0) < 1.0:
            concerns.append(
                "Expenses exceed income - financial sustainability concern"
            )
        
        # Employment concerns
        salary = features.get("gross_salary", 0)
        if 0 < salary < 15000:
            concerns.append(
                "Salary below typical threshold - additional funds evidence recommended"
            )
        
        if features.get("has_employer", 0) == 0:
            concerns.append(
                "Employment verification documentation missing or incomplete"
            )
        
        # Travel history concerns
        if features.get("previous_visa_count", 0) == 0:
            concerns.append(
                "Limited international travel history"
            )
        
        # Document concerns
        if features.get("num_documents_provided", 0) < 3:
            concerns.append(
                "Limited supporting documentation provided"
            )
        
        if not features.get("has_bank_statement", 0):
            concerns.append(
                "Bank statement missing - critical document for financial assessment"
            )
        
        if features.get("avg_doc_clarity", 0) < 0.7:
            concerns.append(
                "Document quality issues detected - may affect readability"
            )
        
        # Trip concerns
        duration = features.get("trip_duration_days", 0)
        if duration > 30:
            concerns.append(
                f"Extended trip duration ({int(duration)} days) may raise overstay concerns"
            )
        elif duration == 0:
            concerns.append(
                "Trip duration not specified or unclear"
            )
        
        if features.get("advance_booking_days", 0) < 7:
            concerns.append(
                "Last-minute travel arrangements may indicate inadequate planning"
            )
        
        # Profile concerns
        if features.get("profile_completeness", 0) < 0.7:
            concerns.append(
                "Application profile incomplete - missing important details"
            )
        
        return concerns if concerns else []
    
    def _generate_improvements(self, concerns: List[str], features: Dict[str, float],
                              context: Dict) -> List[str]:
        """Generate actionable improvement suggestions"""
        improvements = []
        
        # Address financial concerns
        if features.get("avg_monthly_balance", 0) < 3000:
            improvements.append(
                "Provide additional 6-month bank statements showing consistent balance of £3000+"
            )
        
        if features.get("irregular_deposits", 0) > 0:
            improvements.append(
                "Include explanatory letter for large irregular deposits with supporting evidence"
            )
        
        # Address employment concerns
        if features.get("gross_salary", 0) < 20000:
            improvements.append(
                "Supplement with additional proof of funds (savings, investments, sponsorship)"
            )
        
        if features.get("has_employer", 0) == 0:
            improvements.append(
                "Obtain formal employment letter on company letterhead confirming position and salary"
            )
        
        # Address document concerns
        if not features.get("has_employment_letter", 0):
            improvements.append(
                "Include employment verification letter confirming leave approval for travel dates"
            )
        
        if not features.get("has_travel_itinerary", 0):
            improvements.append(
                "Provide detailed travel itinerary including accommodation bookings"
            )
        
        # Address travel history concerns
        if features.get("previous_visa_count", 0) == 0:
            improvements.append(
                "Include copies of passport bio page showing any travel stamps or previous visas"
            )
        
        # Address trip planning concerns
        if features.get("advance_booking_days", 0) < 14:
            improvements.append(
                "Demonstrate travel planning through confirmed hotel and flight bookings"
            )
        
        # Check for similar rejection patterns
        if context.get("similar_rejection_patterns"):
            patterns = context["similar_rejection_patterns"]
            if patterns and len(patterns) > 0:
                improvements.append(
                    "Review caseworker guidance to address common rejection reasons in similar cases"
                )
        
        return improvements if improvements else [
            "Application appears complete - ensure all documents are clear and legible"
        ]
    
    def _assess_risk_factors(self, features: Dict[str, float]) -> Dict[str, str]:
        """Assess different risk categories"""
        risks = {}
        
        # Financial risk
        if features.get("avg_monthly_balance", 0) >= 3000 and \
           features.get("credit_debit_ratio", 0) >= 1.2:
            risks["financial"] = "LOW"
        elif features.get("avg_monthly_balance", 0) >= 2000:
            risks["financial"] = "MEDIUM"
        else:
            risks["financial"] = "HIGH"
        
        # Overstay risk
        duration = features.get("trip_duration_days", 0)
        if duration <= 14 and features.get("previous_visa_count", 0) >= 1:
            risks["overstay"] = "LOW"
        elif duration <= 30:
            risks["overstay"] = "MEDIUM"
        else:
            risks["overstay"] = "HIGH"
        
        # Documentation risk
        if features.get("num_documents_provided", 0) >= 4 and \
           features.get("avg_doc_clarity", 0) >= 0.8:
            risks["documentation"] = "LOW"
        elif features.get("num_documents_provided", 0) >= 3:
            risks["documentation"] = "MEDIUM"
        else:
            risks["documentation"] = "HIGH"
        
        # Employment risk
        if features.get("gross_salary", 0) >= 20000 and \
           features.get("has_employer", 0) > 0:
            risks["employment_verification"] = "LOW"
        elif features.get("has_employer", 0) > 0:
            risks["employment_verification"] = "MEDIUM"
        else:
            risks["employment_verification"] = "HIGH"
        
        return risks
    
    def _extract_policy_references(self, context: Dict) -> List[str]:
        """Extract relevant policy references from RAG context"""
        references = []
        
        guidance = context.get("relevant_guidance", [])
        for item in guidance[:3]:  # Top 3 most relevant
            metadata = item.get("metadata", {})
            source = metadata.get("source", "Unknown")
            page = metadata.get("page", "")
            
            if source != "Unknown":
                ref = f"{source}"
                if page:
                    ref += f" (Page {page})"
                references.append(ref)
        
        if not references:
            references.append("UK Visit Visa Guidelines - General Requirements")
        
        return references
    
    def _get_decision_label(self, decision: str) -> str:
        """Convert decision code to user-friendly label"""
        labels = {
            "LIKELY_APPROVED": "High probability of approval",
            "MODERATE": "Moderate approval chances - improvements recommended",
            "AT_RISK": "Significant concerns - strong improvements needed",
            "LIKELY_REJECTED": "High rejection risk - major issues to address"
        }
        return labels.get(decision, "Assessment completed")


# Singleton instance
rationale_generator = RationaleGenerator()
