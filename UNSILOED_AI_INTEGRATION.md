# Unsiloed AI Integration - Complete Document Upload & Chat Flow

## 🎯 Overview

The document upload and chat system has been **completely redone** to use **Unsiloed AI** for parsing, extraction, and analysis instead of LandingAI.

---

## 📋 What Changed

### 1. **New Service: `unsiloed_parser.py`**
Located at: `/backend/services/unsiloed_parser.py`

**Three main functions:**

#### `parse_document(file_path)` 
- Extracts text from PDF/TXT files
- Sends to Unsiloed AI for markdown conversion
- **Endpoint:** `POST /v1/parse`
- **Fallback:** Uses raw text if API fails

#### `extract_structured_data(markdown, filename, schema)`
- Takes markdown + JSON schema
- Sends to Unsiloed AI for structured extraction
- **Endpoint:** `POST /v1/extract`
- **Returns:** JSON with extracted fields (company info, financials, etc.)

#### `analyze_document_with_ai(markdown, filename, analysis_type)`
- Sends document to Unsiloed AI for comprehensive analysis
- **Endpoint:** `POST /v1/chat/completions`
- **Analysis types:** `financial`, `compliance`, `comprehensive`
- **Returns:** AI-generated insights, risks, recommendations

---

## 🔄 New Upload Flow

### Before (LandingAI):
```
Upload → LandingAI Parse → LandingAI Extract → Save to DB
```

### After (Unsiloed AI):
```
Upload → Unsiloed Parse → Unsiloed Extract → Unsiloed Analyze → Save to DB
                ↓              ↓                    ↓
            Markdown      Structured Data      AI Analysis
```

### Updated Endpoint: `POST /documents/`

**Steps:**
1. **Save file** to `/uploads/{task_id}/{filename}`
2. **Parse** with Unsiloed AI → markdown
3. **Extract** structured data (39-field schema) → JSON
4. **Analyze** with Unsiloed AI → comprehensive insights
5. **Compute** financial metrics via Pathway
6. **Store** everything in database:
   - `extraction_json`: Structured data from Unsiloed
   - `meta_json`: AI analysis + categorized data + confidence scores
   - `red_flags`: Combined insights from all sources
7. **Index** for RAG retrieval
8. **Return** rich response with all data

**Response includes:**
```json
{
  "id": "doc_123",
  "filename": "financial-report.pdf",
  "ingested": true,
  "extraction": { /* structured data */ },
  "ai_analysis": { /* AI insights */ },
  "metrics": { /* computed ratios */ },
  "categorized_data": { /* financial, company, deal, risk, operational */ }
}
```

---

## 💬 New Chat Flow

### Updated Endpoint: `POST /chat/`

**Steps:**
1. **Load** all documents for task from database
2. **Extract** Unsiloed AI data:
   - `extraction_json`: Structured fields
   - `meta_json.ai_analysis`: AI-generated insights
3. **Compute** financial metrics from extracted data
4. **Multi-Query RAG**:
   - Decompose user question into sub-queries
   - Search indexed documents for each sub-query
   - Retrieve relevant chunks
   - Synthesize answer
5. **Enhance** answer with Unsiloed AI analyses:
   ```
   [RAG Answer]
   
   --- AI-Powered Insights from Unsiloed ---
   financial-report.pdf:
     • Revenue Growth: 24% CAGR
     • Risk Level: High
     • Recommendations: [...]
   ```
6. **Return** complete answer with citations

---

## 🔑 Environment Variables

Add to `.env`:

```bash
# Unsiloed AI Configuration
UNSILOED_API_KEY=your_unsiloed_api_key_here
UNSILOED_BASE_URL=https://api.unsiloed.ai/v1
```

---

## 📊 Data Storage

### Database Schema (Updated)

**`Document` table:**
- `extraction_json` (TEXT): Unsiloed AI extracted structured data
- `meta_json` (TEXT): JSON containing:
  ```json
  {
    "parsed": true,
    "ai_analysis": { /* Unsiloed AI analysis */ },
    "categorized": { /* financial, company, deal, etc. */ },
    "extraction_confidence": 0.95
  }
  ```
- `red_flags` (TEXT): Combined insights from all analyses

---

## 🎭 Fallback Behavior

**The system NEVER fails silently:**

1. **Parse fails?** → Uses raw text extraction
2. **Extract fails?** → Returns empty extraction + logs error
3. **AI Analysis fails?** → Returns empty analysis + logs error
4. **RAG fails?** → Falls back to direct Gemini answer

**All failures are logged with:** `logger.error()` + descriptive messages

---

## 🔍 How Answers Use Unsiloed Data

When you ask: *"What's the company's revenue?"*

**System does:**

1. **Retrieves** `extraction_json`:
   ```json
   {
     "revenue": "50M",
     "revenue_growth": "24%",
     "fiscal_year": "2024"
   }
   ```

2. **Retrieves** `ai_analysis`:
   ```json
   {
     "financial_health": "Strong revenue growth with...",
     "risks": ["Customer concentration"],
     "recommendations": ["Diversify customer base"]
   }
   ```

3. **Combines** with RAG search results

4. **Generates** comprehensive answer using all sources

---

## ✅ Testing

**Upload a document:**
```bash
curl -X POST "http://localhost:8000/documents/?task_id=test-123" \
  -F "file=@financial-report.pdf"
```

**Check logs for:**
- `📄 Parsing document: financial-report.pdf`
- `📡 Calling Unsiloed AI parse endpoint...`
- `✅ Successfully parsed financial-report.pdf`
- `🧩 Extracting structured data from: financial-report.pdf`
- `✅ Successfully extracted structured data`
- `🤖 Analyzing financial-report.pdf with Unsiloed AI`

**Ask a question:**
```bash
curl -X POST "http://localhost:8000/chat/?task_id=test-123" \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the revenue?"}'
```

**Response includes:**
- Structured data from Unsiloed AI extraction
- AI analysis insights
- RAG-retrieved context
- Combined comprehensive answer

---

## 🚀 Benefits

1. **Single AI Provider:** All parsing/extraction/analysis via Unsiloed AI
2. **Comprehensive Analysis:** AI insights stored and used in answers
3. **Better Answers:** Combines structured data + AI analysis + RAG
4. **Transparent Logging:** Every step logged clearly
5. **Resilient:** Graceful fallbacks, never silent failures
6. **Rich Metadata:** Everything stored for future queries

---

## 📝 Next Steps

1. **Set** `UNSILOED_API_KEY` in `.env`
2. **Upload** test documents
3. **Verify** logs show Unsiloed AI calls
4. **Ask** questions and see AI-enhanced answers
5. **Monitor** database to see stored AI analyses

---

## 🐛 Troubleshooting

**No AI analysis in answers?**
- Check `meta_json` in database has `ai_analysis` field
- Verify Unsiloed AI API key is valid
- Check logs for "✅ Analysis complete"

**Extraction always empty?**
- Check Unsiloed AI API endpoint is correct
- Verify schema is compatible with Unsiloed API
- Check logs for error messages

**Getting mock responses?**
- Check `app/unsiloed_client.py` logs for API key warnings
- Ensure API key doesn't start with "your_"
- Look for "🔶 MOCK RESPONSE" in logs

---

## 🎉 Summary

**Before:** LandingAI → Basic extraction → Simple answers

**After:** Unsiloed AI → Parse + Extract + Analyze → Rich AI-powered answers with comprehensive insights!
