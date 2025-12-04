"""
Test script for AI Rule Engine
Run this to verify AI components are working correctly
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.ai.ai_engine import ai_engine


async def test_ai_engine():
    """Test the AI Rule Engine components"""
    
    print("=" * 60)
    print("VisaGuard AI Rule Engine - Test Suite")
    print("=" * 60)
    
    # Test 1: System Status
    print("\n[Test 1] Checking system status...")
    status = ai_engine.get_system_status()
    print(f"✓ Model Type: {status['model_type']}")
    print(f"✓ Knowledge Base: {status['knowledge_base']['status']}")
    print(f"✓ Version: {status['version']}")
    
    # Test 2: Knowledge Base
    print("\n[Test 2] Knowledge base statistics...")
    kb_stats = ai_engine.get_knowledge_base_status()
    print(f"✓ Caseworker guidance chunks: {kb_stats['caseworker_guidance_chunks']}")
    print(f"✓ Rejection patterns: {kb_stats['rejection_patterns']}")
    print(f"✓ Total documents: {kb_stats['total_documents']}")
    
    # Test 3: Sample Application Analysis
    print("\n[Test 3] Analyzing sample application...")
    
    # Create sample application data
    application_data = {
        "id": "TEST-001",
        "visa_type": "uk_visit",
        "full_name": "Test Applicant",
        "date_of_birth": "1990-01-01",
        "passport_number": "TEST123456",
        "email": "test@example.com",
        "phone": "+44 1234567890",
        "occupation": "Software Engineer",
        "trip_details": {
            "start_date": "2025-06-01",
            "end_date": "2025-06-15",
            "purpose": "Tourism"
        },
        "previous_visas": [
            {"country": "USA", "year": 2023},
            {"country": "Schengen", "year": 2022}
        ]
    }
    
    # Simulate document paths (in real scenario, these would be actual PDFs)
    # For testing, we'll use mock features
    from app.ai.feature_extractor import feature_extractor
    
    # Mock document analysis
    mock_document_analysis = {
        "bank_statement": {
            "financial_metrics": {
                "total_credits": 30000,
                "total_debits": 20000,
                "average_credit": 5000,
                "average_debit": 3333,
                "transaction_count": 50,
                "net_flow": 10000,
                "largest_credit": 8000,
                "largest_debit": 5000
            }
        },
        "salary_slip": {
            "gross_salary": 35000,
            "net_salary": 27000,
            "employer": "Tech Corp Ltd",
            "employee_id": "EMP123"
        }
    }
    
    # Extract features
    features = feature_extractor.extract_features(
        mock_document_analysis, 
        application_data
    )
    
    print(f"✓ Extracted {len(features)} features")
    
    # Get prediction
    from app.ai.scoring_model import scoring_model
    prediction = scoring_model.predict(features)
    
    print(f"✓ Confidence Score: {prediction['confidence_score']:.2f}")
    print(f"✓ Decision: {prediction['decision']}")
    print(f"✓ Model Type: {prediction['model_type']}")
    
    # Generate rationale
    from app.ai.rationale_generator import rationale_generator
    
    summary = "Application for UK tourist visa. Applicant: Test Applicant. Average monthly balance: £5000. Annual salary: £35000. Previous visa count: 2."
    
    rationale = rationale_generator.generate_rationale(
        prediction, 
        features, 
        summary
    )
    
    print(f"\n✓ Strengths ({len(rationale['strengths'])}):")
    for strength in rationale['strengths'][:3]:
        print(f"  • {strength}")
    
    print(f"\n✓ Concerns ({len(rationale['concerns'])}):")
    for concern in rationale['concerns'][:3]:
        print(f"  • {concern}")
    
    print(f"\n✓ Improvements ({len(rationale['improvement_suggestions'])}):")
    for improvement in rationale['improvement_suggestions'][:3]:
        print(f"  • {improvement}")
    
    print(f"\n✓ Risk Factors:")
    for risk_type, level in rationale['risk_factors'].items():
        print(f"  • {risk_type}: {level}")
    
    # Test 4: Feature Extraction
    print("\n[Test 4] Feature extraction details...")
    print(f"✓ Financial features: {sum(1 for k in features if 'balance' in k or 'credit' in k or 'debit' in k)}")
    print(f"✓ Employment features: {sum(1 for k in features if 'salary' in k or 'employer' in k)}")
    print(f"✓ Document features: {sum(1 for k in features if 'has_' in k or 'doc' in k)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("All tests completed successfully! ✓")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Add caseworker guidance PDFs to app/ai/data/caseworker_guidance/")
    print("2. Add rejection letter samples to app/ai/data/rejection_samples/")
    print("3. Ingest documents using ai_engine.ingest_policy_document()")
    print("4. Test with real PDF documents")
    print("5. Train ML model with historical data when available")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_ai_engine())
