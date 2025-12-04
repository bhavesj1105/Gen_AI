# VisaGuard AI Rule Engine

## Overview

The VisaGuard AI Rule Engine is a sophisticated visa application analysis system that combines:

- **Document Processing**: OCR and intelligent text extraction from PDFs
- **Knowledge Base (RAG)**: Retrieval Augmented Generation using caseworker guidance
- **Feature Engineering**: Extract 20+ financial, employment, and profile features
- **ML Scoring**: Hybrid rule-based and machine learning prediction
- **Explainable AI**: Generate detailed rationale with policy references

## Key Features

✅ **Intelligent Document Analysis**
- Bank statements (financial metrics extraction)
- Salary slips (employment verification)
- Passport copies (identity verification)
- Travel documents (itinerary validation)

✅ **RAG-Powered Decision Making**
- Learn from official caseworker guidance
- Pattern recognition from rejection letters
- Policy-backed recommendations

✅ **Confidence Scoring**
- 0.0 - 1.0 confidence score
- Decision categories: LIKELY_APPROVED, MODERATE, AT_RISK, LIKELY_REJECTED
- Risk assessment across multiple dimensions

✅ **Actionable Insights**
- Strengths and concerns identification
- Improvement suggestions
- Policy references
- Risk factor breakdown

## Architecture

```
User Uploads Documents
    ↓
Document Processor (OCR, Text Extraction)
    ↓
Feature Extractor (20+ features)
    ↓
Scoring Model (Rule-Based or ML)
    ↓
Knowledge Base Query (RAG)
    ↓
Rationale Generator
    ↓
Comprehensive Analysis Report
```

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Up Knowledge Base

```python
from app.ai.ai_engine import ai_engine

# Ingest caseworker guidance
ai_engine.ingest_policy_document(
    pdf_path="data/uk_visit_guidance.pdf",
    document_name="UK Visit Visa Guidance"
)
```

### 3. Analyze Application

```python
# Prepare data
application_data = {
    "id": "APP-001",
    "visa_type": "uk_visit",
    "full_name": "John Doe",
    # ... more fields
}

document_paths = {
    "bank_statement": "path/to/bank_statement.pdf",
    "salary_slip": "path/to/salary_slip.pdf"
}

# Run analysis
result = await ai_engine.analyze_application(
    application_data=application_data,
    document_paths=document_paths
)

print(f"Decision: {result['decision']}")
print(f"Confidence: {result['confidence_score']:.0%}")
```

## API Endpoints

### Analyze Application
```http
POST /api/ai/analyze
Content-Type: multipart/form-data

application_id: string
visa_type: string
full_name: string
bank_statement: file (PDF)
salary_slip: file (PDF, optional)
employment_letter: file (PDF, optional)
```

### Response
```json
{
  "confidence_score": 0.78,
  "decision": "LIKELY_APPROVED",
  "strengths": [...],
  "concerns": [...],
  "improvement_suggestions": [...],
  "risk_factors": {...},
  "policy_references": [...]
}
```

## Components

### 1. Document Processor (`document_processor.py`)
- PDF text extraction (PyMuPDF)
- OCR for scanned documents (PaddleOCR)
- Table extraction (pdfplumber)
- Bank statement analysis
- Salary slip parsing

### 2. Knowledge Base (`knowledge_base.py`)
- Vector embeddings (sentence-transformers)
- Vector database (ChromaDB)
- Policy document ingestion
- Rejection pattern learning
- Semantic search and retrieval

### 3. Feature Extractor (`feature_extractor.py`)
- Financial health features (12 features)
- Employment stability features (5 features)
- Travel history features (3 features)
- Document quality features (6 features)
- Profile completeness features (2 features)

### 4. Scoring Model (`scoring_model.py`)
- Rule-based scoring system (default)
- ML classifier (GradientBoosting)
- Weighted scoring across dimensions
- Confidence calibration

### 5. Rationale Generator (`rationale_generator.py`)
- Strength identification
- Concern detection
- Improvement recommendations
- Risk factor assessment
- Policy reference extraction

## Feature List

| Category | Feature | Description |
|----------|---------|-------------|
| Financial | avg_monthly_balance | Average bank balance |
| Financial | credit_debit_ratio | Income vs expenses |
| Financial | irregular_deposits | Large unusual deposits |
| Financial | overdraft_risk | Risk of insufficient funds |
| Employment | gross_salary | Annual gross salary |
| Employment | has_employer | Employer verified |
| Employment | deduction_ratio | Tax/deduction percentage |
| Travel | previous_visa_count | Number of previous visas |
| Travel | previous_uk_visit | Has visited UK before |
| Travel | trip_duration_days | Length of planned trip |
| Documents | num_documents_provided | Total documents uploaded |
| Documents | has_bank_statement | Bank statement present |
| Documents | has_salary_slip | Salary slip present |
| Documents | avg_doc_clarity | Document quality score |
| Profile | profile_completeness | Application form completeness |
| Profile | advance_booking_days | How far in advance booked |

## Scoring Weights (Rule-Based)

- **Financial Health**: 40%
- **Employment Stability**: 25%
- **Travel History**: 15%
- **Document Quality**: 10%
- **Profile Completeness**: 10%

## Decision Thresholds

| Score Range | Decision | Meaning |
|-------------|----------|---------|
| 0.75 - 1.00 | LIKELY_APPROVED | High approval probability |
| 0.55 - 0.74 | MODERATE | Decent chances, improvements helpful |
| 0.35 - 0.54 | AT_RISK | Significant concerns exist |
| 0.00 - 0.34 | LIKELY_REJECTED | Major issues to address |

## Training ML Model

Collect historical data and train:

```python
training_data = [
    {
        "features": { ... },  # All 20+ features
        "approved": True      # Actual outcome
    },
    # ... 100+ samples
]

result = ai_engine.train_model(training_data)
print(f"Accuracy: {result['train_accuracy']:.2%}")
```

## Testing

Run the test suite:

```bash
cd backend
python test_ai_engine.py
```

Expected output:
```
✓ Model Type: rule_based
✓ Knowledge Base: ready
✓ Confidence Score: 0.78
✓ Decision: LIKELY_APPROVED
✓ Strengths (5)
✓ Concerns (2)
✓ Improvements (3)
All tests completed successfully! ✓
```

## Performance

- **Document Processing**: 2-5 seconds per PDF
- **Feature Extraction**: < 1 second
- **Scoring**: < 100ms (rule-based), < 200ms (ML)
- **RAG Query**: 200-500ms
- **Total Analysis Time**: 5-10 seconds per application

## Privacy & Security

- ✅ All processing happens locally
- ✅ No data sent to external APIs (except optional LLM)
- ✅ Documents encrypted at rest
- ✅ GDPR compliant
- ✅ Anonymized training data

## Roadmap

### Phase 1 (Current)
- ✅ Rule-based scoring
- ✅ Document processing
- ✅ RAG system
- ✅ Basic ML framework

### Phase 2 (Next)
- 🔄 ML model training with real data
- 🔄 Additional visa types (Student, Work)
- 🔄 Advanced NER for entity extraction
- 🔄 Integration with LLM for rationale

### Phase 3 (Future)
- ⏳ Multi-language support
- ⏳ Real-time document verification
- ⏳ Fraud detection
- ⏳ API for third-party integrations

## Documentation

- [Architecture Overview](../docs/ai-rule-engine-architecture.md)
- [Setup Guide](../docs/ai-setup-guide.md)
- [API Documentation](../docs/api-documentation.md)

## Support

For questions or issues:
1. Check logs in `backend/logs/`
2. Review test output
3. Consult setup guide
4. Open an issue on GitHub

## License

Proprietary - VisaGuard Platform
