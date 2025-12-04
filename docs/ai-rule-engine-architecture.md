# AI Rule Engine - Architecture Document

## Overview
The VisaGuard AI Rule Engine uses a hybrid approach combining:
1. **RAG (Retrieval Augmented Generation)** for policy understanding
2. **Document Analysis** for applicant document verification
3. **ML Scoring Model** for confidence prediction
4. **Rationale Generation** for explainable decisions

## System Components

### 1. Document Ingestion Pipeline
```
Caseworker Guidance + Rejection Letters
    ↓
PDF/Text Extraction → Chunking → Embeddings
    ↓
Vector Database (ChromaDB/FAISS)
```

### 2. Applicant Document Processing
```
User Uploads (Salary slips, Bank statements, etc.)
    ↓
OCR (Tesseract/PaddleOCR) → Text Extraction
    ↓
Entity Recognition (NER) → Data Extraction
    ↓
Financial Analysis → Risk Scoring
```

### 3. AI Decision Engine
```
Policy Retrieval (RAG) + Document Analysis
    ↓
Feature Engineering → ML Model (XGBoost/LightGBM)
    ↓
Confidence Score + Rationale + Improvement Points
```

## Technology Stack

### Core ML/AI
- **LLM**: Local model via Ollama (llama3/mistral) or OpenAI API
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector DB**: ChromaDB (local, persistent)
- **ML Framework**: scikit-learn, XGBoost
- **OCR**: PaddleOCR (multi-language support)

### Document Processing
- **PDF Parsing**: PyMuPDF (fitz), pdfplumber
- **Table Extraction**: camelot-py, tabula-py
- **NER**: spaCy (en_core_web_lg)
- **Financial Analysis**: pandas, numpy

## Data Flow

### Phase 1: Knowledge Base Creation
1. Ingest caseworker guidance PDFs
2. Parse rejection letter patterns
3. Create embeddings and store in vector DB
4. Build rule templates from patterns

### Phase 2: Application Analysis
1. User uploads documents
2. OCR and text extraction
3. Entity recognition (dates, amounts, names)
4. Financial health analysis
5. Query knowledge base for relevant policies
6. Generate compliance check

### Phase 3: Scoring & Reasoning
1. Feature extraction from documents
2. ML model prediction
3. RAG-based rationale generation
4. Improvement recommendations

## Output Format
```json
{
  "application_id": "uuid",
  "confidence_score": 0.75,
  "decision": "LIKELY_APPROVED",
  "rationale": {
    "strengths": [
      "Stable employment for 3+ years",
      "Sufficient funds demonstrated"
    ],
    "concerns": [
      "Travel history limited",
      "Bank statements show irregular deposits"
    ]
  },
  "policy_references": [
    "Caseworker Guidance v9.0 - Financial Requirements",
    "Visit Visa Guidelines Section 3.2"
  ],
  "improvement_suggestions": [
    "Provide additional proof of employment stability",
    "Include letter from employer confirming leave approval"
  ],
  "risk_factors": {
    "financial": "LOW",
    "overstay": "MEDIUM",
    "documentation": "LOW"
  }
}
```

## Model Training Approach

### Initial Phase (Rule-Based + RAG)
- Use RAG to extract rules from caseworker guidance
- Pattern matching from rejection letters
- Rule-based scoring system

### Advanced Phase (ML Training)
- Collect anonymized historical data
- Train supervised model on approved/rejected cases
- Features: financial metrics, document quality, compliance scores
- Regular retraining with new data

## File Structure
```
backend/app/ai/
├── __init__.py
├── document_processor.py      # OCR, text extraction
├── embeddings.py               # Vector embeddings
├── knowledge_base.py           # RAG system
├── feature_extractor.py        # Feature engineering
├── scoring_model.py            # ML scoring
├── rationale_generator.py      # Explanation system
├── models/                     # Trained models
│   ├── visa_classifier.pkl
│   └── feature_scaler.pkl
└── data/
    ├── caseworker_guidance/    # Policy documents
    ├── rejection_samples/      # Sample rejections
    └── vectordb/               # ChromaDB storage
```

## Privacy & Security
- All processing happens locally
- No data sent to external APIs (except optional LLM)
- Encryption for stored documents
- GDPR compliance for data retention
