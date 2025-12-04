# Testing & Verification Checklist

## ⚠️ DO NOT COMMIT UNTIL ALL TESTS PASS

## Current Status: NOT TESTED ❌

### Created Files (Not Yet Verified)
- ✅ Created: `backend/app/ai/` (7 modules, ~2000 lines)
- ✅ Created: API routes, test scripts, documentation
- ❌ **NOT INSTALLED**: Required dependencies
- ❌ **NOT TESTED**: Any functionality
- ❌ **NOT VERIFIED**: Code runs without errors

---

## Testing Plan

### Phase 1: Environment Setup ⏳

#### 1.1 Fix SSL Certificate Issue
```bash
# Option A: Use pip with --trusted-host
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org PyMuPDF

# Option B: Update certificates
/Applications/Python\ 3.11/Install\ Certificates.command

# Option C: Use conda (if available)
conda install -c conda-forge pymupdf
```

#### 1.2 Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

**Expected**: All packages install without errors

---

### Phase 2: Unit Tests ⏳

#### 2.1 Import Tests
```python
# Test all modules can be imported
python -c "from app.ai.document_processor import document_processor"
python -c "from app.ai.knowledge_base import knowledge_base"
python -c "from app.ai.feature_extractor import feature_extractor"
python -c "from app.ai.scoring_model import scoring_model"
python -c "from app.ai.rationale_generator import rationale_generator"
python -c "from app.ai.ai_engine import ai_engine"
```

**Expected**: No import errors

#### 2.2 Component Tests
```bash
# Run full test suite
cd backend
python test_ai_engine.py
```

**Expected Output**:
```
[Test 1] Checking system status...
✓ Model Type: rule_based
✓ Knowledge Base: needs_data
✓ Version: 1.0.0

[Test 2] Knowledge base statistics...
✓ Caseworker guidance chunks: 0
✓ Rejection patterns: 0

[Test 3] Analyzing sample application...
✓ Extracted 28 features
✓ Confidence Score: 0.XX
✓ Decision: (LIKELY_APPROVED/MODERATE/AT_RISK/LIKELY_REJECTED)

All tests completed successfully! ✓
```

---

### Phase 3: Integration Tests ⏳

#### 3.1 API Endpoint Test
```bash
# Start server
uvicorn app.main:app --reload --port 8000

# In another terminal, test AI status endpoint
curl http://localhost:8000/api/ai/status
```

**Expected**: JSON response with system status

#### 3.2 File Upload Test (with dummy PDF)
```bash
# Create a simple test PDF
echo "Test document" > test.txt
# Convert to PDF or use existing PDF

# Test analysis endpoint
curl -X POST http://localhost:8000/api/ai/analyze \
  -F "application_id=TEST-001" \
  -F "visa_type=uk_visit" \
  -F "full_name=Test User" \
  -F "bank_statement=@test_statement.pdf"
```

**Expected**: Analysis result JSON

---

### Phase 4: Code Quality Checks ⏳

#### 4.1 Syntax Check
```bash
python -m py_compile backend/app/ai/*.py
```

**Expected**: No syntax errors

#### 4.2 Type Checking (Optional)
```bash
pip install mypy
mypy backend/app/ai/
```

#### 4.3 Code Formatting Check
```bash
pip install black
black --check backend/app/ai/
```

---

### Phase 5: Real Document Test ⏳

#### 5.1 Test with Actual PDF
```python
from app.ai.document_processor import document_processor

# Test with a real PDF
result = document_processor.extract_text_from_pdf("path/to/real/document.pdf")
print(f"Extraction method: {result['extraction_method']}")
print(f"Pages: {result['metadata']['page_count']}")
print(f"Text length: {len(result['text'])}")
```

**Expected**: Text successfully extracted

#### 5.2 Test OCR (if scanned PDF)
```python
# Test with scanned document
result = document_processor.extract_text_from_pdf("path/to/scanned.pdf")
assert result['extraction_method'] in ['ocr', 'ocr_fallback']
```

---

### Phase 6: Knowledge Base Test ⏳

#### 6.1 Test Ingestion
```python
from app.ai.knowledge_base import knowledge_base

# Test with sample PDF
result = knowledge_base.ingest_caseworker_guidance(
    pdf_path="test_guidance.pdf",
    document_name="Test Guidance"
)
print(f"Chunks ingested: {result['chunks_ingested']}")
```

**Expected**: Document successfully ingested

#### 6.2 Test Query
```python
# Test retrieval
results = knowledge_base.query_guidance(
    "What are the financial requirements for UK tourist visa?"
)
print(f"Found {len(results)} relevant chunks")
```

---

### Phase 7: End-to-End Test ⏳

#### 7.1 Full Application Analysis
```python
import asyncio
from app.ai.ai_engine import ai_engine

async def test_full_analysis():
    application_data = {
        "id": "E2E-TEST-001",
        "visa_type": "uk_visit",
        "full_name": "End to End Test",
        "date_of_birth": "1990-01-01",
        "passport_number": "TEST123456",
        "email": "test@example.com",
        "trip_details": {
            "start_date": "2025-06-01",
            "end_date": "2025-06-15"
        },
        "previous_visas": []
    }
    
    document_paths = {
        "bank_statement": "path/to/real/bank_statement.pdf",
        "salary_slip": "path/to/real/salary_slip.pdf"
    }
    
    result = await ai_engine.analyze_application(
        application_data=application_data,
        document_paths=document_paths
    )
    
    # Verify result structure
    assert "confidence_score" in result
    assert "decision" in result
    assert "strengths" in result
    assert "concerns" in result
    assert "improvement_suggestions" in result
    assert "risk_factors" in result
    
    print("✓ E2E test passed!")
    return result

result = asyncio.run(test_full_analysis())
```

---

## Known Issues to Check

### 1. SSL Certificate Issues
- [ ] Verify certificates installed
- [ ] Test pip install works
- [ ] Alternative: use conda or manual downloads

### 2. OCR Model Download
- [ ] PaddleOCR downloads models on first run (~100MB)
- [ ] Check internet connection
- [ ] Verify models downloaded to cache

### 3. ChromaDB Initialization
- [ ] Verify directory permissions
- [ ] Check disk space (vector DB needs storage)
- [ ] Test persistence across restarts

### 4. Memory Requirements
- [ ] Test with limited RAM scenarios
- [ ] Monitor memory usage during OCR
- [ ] Check for memory leaks

### 5. File Path Issues
- [ ] Test with absolute paths
- [ ] Test with relative paths
- [ ] Verify uploads directory creation

---

## Performance Benchmarks to Verify

| Operation | Expected Time | Actual Time | Status |
|-----------|---------------|-------------|--------|
| Import modules | <2s | - | ⏳ |
| PDF text extraction | <1s | - | ⏳ |
| PDF OCR | 2-5s | - | ⏳ |
| Feature extraction | <1s | - | ⏳ |
| RAG query | 200-500ms | - | ⏳ |
| ML prediction | <200ms | - | ⏳ |
| Full analysis | 5-10s | - | ⏳ |

---

## Commit Checklist (Do NOT commit until all checked)

- [ ] All dependencies installed successfully
- [ ] All imports work without errors
- [ ] Test suite passes (test_ai_engine.py)
- [ ] API endpoints respond correctly
- [ ] At least one real PDF processed successfully
- [ ] Knowledge base ingestion works
- [ ] End-to-end test completes
- [ ] No critical bugs or errors
- [ ] Documentation reviewed and accurate
- [ ] Performance meets expectations

---

## If Tests Fail

### Document Issues Found
```
Issue: [Description]
File: [Path to problematic file]
Error: [Error message]
Solution: [How to fix]
Status: [Fixed/Pending]
```

### Do NOT Commit Until
1. All issues documented
2. Critical issues fixed
3. All tests pass
4. Code review completed

---

## Commands to Run (In Order)

```bash
# 1. Fix SSL (if needed)
/Applications/Python\ 3.11/Install\ Certificates.command

# 2. Install dependencies
cd backend
pip install -r requirements.txt

# 3. Run import tests
python -c "from app.ai.ai_engine import ai_engine; print('✓ Imports work')"

# 4. Run test suite
python test_ai_engine.py

# 5. Test API
uvicorn app.main:app --reload --port 8000
# In another terminal:
curl http://localhost:8000/api/ai/status

# 6. Only after ALL tests pass:
# git checkout -b feature/ai-rule-engine
# git add .
# git commit -m "Add AI Rule Engine with full testing"
```

---

## Current Status: ⚠️ TESTING REQUIRED

**DO NOT COMMIT** until this file shows:
```
## Current Status: ✅ ALL TESTS PASSED
```

---

Last Updated: 3 December 2025
Next Action: Install dependencies and run tests
