# AI Rule Engine - Setup Guide

## Overview
The VisaGuard AI Rule Engine provides intelligent visa application analysis using a hybrid approach combining Machine Learning and Retrieval Augmented Generation (RAG).

## Prerequisites

### System Requirements
- Python 3.11+
- 8GB RAM minimum (16GB recommended for ML training)
- 5GB free disk space for models and vector database

### Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

## Quick Start

### 1. Initialize Knowledge Base

First, ingest caseworker guidance documents:

```python
from app.ai.ai_engine import ai_engine

# Ingest UK Caseworker Guidance
result = ai_engine.ingest_policy_document(
    pdf_path="data/caseworker_guidance/uk_visit_visa_v9.pdf",
    document_name="UK Visit Visa Guidance v9.0"
)

# Ingest rejection letter samples
ai_engine.ingest_rejection_letter(
    pdf_path="data/rejection_samples/sample_rejection_001.pdf",
    letter_id="rejection_001",
    reason="insufficient_funds"
)
```

### 2. Analyze Application

```python
# Prepare application data
application_data = {
    "id": "APP-12345",
    "visa_type": "uk_visit",
    "full_name": "John Doe",
    "date_of_birth": "1990-01-01",
    "passport_number": "AB1234567",
    "trip_details": {
        "start_date": "2025-06-01",
        "end_date": "2025-06-15"
    },
    "previous_visas": []
}

# Map document paths
document_paths = {
    "bank_statement": "uploads/user_123/bank_statement.pdf",
    "salary_slip": "uploads/user_123/salary_slip.pdf",
    "employment_letter": "uploads/user_123/employment_letter.pdf"
}

# Run analysis
result = await ai_engine.analyze_application(
    application_data=application_data,
    document_paths=document_paths
)

print(f"Decision: {result['decision']}")
print(f"Confidence: {result['confidence_score']:.2f}")
print(f"Strengths: {result['strengths']}")
print(f"Concerns: {result['concerns']}")
print(f"Improvements: {result['improvement_suggestions']}")
```

## Directory Structure

```
backend/app/ai/
├── __init__.py
├── ai_engine.py              # Main orchestrator
├── document_processor.py     # OCR & document parsing
├── knowledge_base.py          # RAG system
├── feature_extractor.py       # Feature engineering
├── scoring_model.py           # ML scoring model
├── rationale_generator.py     # Explanation system
├── data/
│   ├── caseworker_guidance/  # Policy PDFs
│   ├── rejection_samples/    # Rejection letter PDFs
│   └── vectordb/             # ChromaDB storage
└── models/
    ├── visa_classifier.pkl   # Trained ML model
    └── feature_scaler.pkl    # Feature scaler
```

## Knowledge Base Setup

### Add Caseworker Guidance

Place PDF documents in `backend/app/ai/data/caseworker_guidance/`:

```
caseworker_guidance/
├── uk_visit_visa_guidance.pdf
├── uk_student_visa_guidance.pdf
└── uk_work_visa_guidance.pdf
```

Ingest them:

```python
import os
from app.ai.ai_engine import ai_engine

guidance_dir = "app/ai/data/caseworker_guidance"
for filename in os.listdir(guidance_dir):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(guidance_dir, filename)
        result = ai_engine.ingest_policy_document(
            pdf_path=pdf_path,
            document_name=filename.replace(".pdf", "")
        )
        print(f"Ingested: {result}")
```

### Add Rejection Letter Samples

Place rejection PDFs in `backend/app/ai/data/rejection_samples/`:

```python
rejection_dir = "app/ai/data/rejection_samples"
for idx, filename in enumerate(os.listdir(rejection_dir)):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(rejection_dir, filename)
        result = ai_engine.ingest_rejection_letter(
            pdf_path=pdf_path,
            letter_id=f"rejection_{idx:03d}"
        )
        print(f"Ingested: {result}")
```

## Model Training (Optional)

The system works with rule-based scoring initially. For ML-based scoring, train with historical data:

```python
# Prepare training data
training_data = [
    {
        "features": {
            "avg_monthly_balance": 5000,
            "gross_salary": 35000,
            "previous_visa_count": 2,
            # ... all other features
        },
        "approved": True
    },
    # ... more samples (minimum 100 recommended)
]

# Train model
result = ai_engine.train_model(training_data)
print(f"Training accuracy: {result['train_accuracy']:.2f}")
```

## API Integration

Add to FastAPI routes:

```python
from fastapi import FastAPI, UploadFile, File
from app.ai.ai_engine import ai_engine

@app.post("/api/analyze")
async def analyze_application(
    application_data: dict,
    bank_statement: UploadFile = File(...),
    salary_slip: UploadFile = File(None)
):
    # Save uploaded files
    doc_paths = {}
    if bank_statement:
        path = save_upload(bank_statement)
        doc_paths["bank_statement"] = path
    if salary_slip:
        path = save_upload(salary_slip)
        doc_paths["salary_slip"] = path
    
    # Analyze
    result = await ai_engine.analyze_application(
        application_data=application_data,
        document_paths=doc_paths
    )
    
    return result

@app.get("/api/ai/status")
async def get_ai_status():
    return ai_engine.get_system_status()
```

## Performance Tips

### Document Processing
- **OCR**: PaddleOCR works best with high-resolution scans (300 DPI+)
- **PDFs**: Native text PDFs process 10x faster than scanned ones
- **Batch Processing**: Use Celery tasks for large volumes

### Knowledge Base
- **Chunking**: Default 1000 characters works well for policies
- **Embeddings**: sentence-transformers models are fast and accurate
- **Vector DB**: ChromaDB persists automatically, no setup needed

### ML Model
- **Training Data**: Minimum 100 samples, 1000+ recommended for production
- **Features**: All 20+ features improve accuracy
- **Updates**: Retrain monthly with new approved/rejected cases

## Monitoring

Check system status:

```python
status = ai_engine.get_system_status()
print(f"Model Type: {status['model_type']}")
print(f"Knowledge Base: {status['knowledge_base']}")
```

## Troubleshooting

### OCR Issues
```bash
# If PaddleOCR fails to install
pip install paddlepaddle==2.5.1
pip install paddleocr
```

### ChromaDB Issues
```bash
# Reset vector database if corrupted
rm -rf backend/app/ai/data/vectordb/*
# Re-ingest documents
```

### Memory Issues
```python
# Process documents one at a time
# Adjust chunk size in knowledge_base.py
chunk_size = 500  # Reduce if needed
```

## Example Output

```json
{
  "analysis_id": "abc123",
  "confidence_score": 0.78,
  "decision": "LIKELY_APPROVED",
  "decision_label": "High probability of approval",
  "strengths": [
    "Strong financial position with average balance of £5,200",
    "Stable employment with gross salary of £35,000 per annum",
    "Positive travel history with 3 previous visas"
  ],
  "concerns": [
    "Limited UK travel history"
  ],
  "improvement_suggestions": [
    "Include detailed travel itinerary with confirmed bookings"
  ],
  "risk_factors": {
    "financial": "LOW",
    "overstay": "LOW",
    "documentation": "LOW",
    "employment_verification": "LOW"
  },
  "policy_references": [
    "UK Visit Visa Guidance v9.0 (Page 12)",
    "Financial Requirements Section 3.2"
  ]
}
```

## Next Steps

1. **Collect Data**: Gather caseworker guidance PDFs
2. **Ingest Knowledge**: Load documents into knowledge base
3. **Test Analysis**: Try with sample applications
4. **Gather Feedback**: Collect real approval/rejection outcomes
5. **Train Model**: Use historical data to train ML model
6. **Monitor & Improve**: Track accuracy and retrain regularly

## Support

For issues or questions:
- Check logs in `backend/logs/`
- Review feature extraction in debug mode
- Test individual components separately
