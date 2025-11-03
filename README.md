# Unsiloed Multi-Agent Document Platform# Diligent 🔍



A sophisticated multi-agent system for **compliance auditing** and **financial analysis** using **Unsiloed AI**, built with FastAPI and Streamlit.**AI-Powered M&A Due Diligence Assistant**



## 🌟 FeaturesDiligent assists deal teams by extracting structured data from financial documents, performing semantic search across datarooms, and providing AI-generated insights with full citations. Built for analysts who need fast document review with transparent, verifiable sources.



### 🏢 Two Specialized Applications> **⚠️ Important:** This tool **assists** analysts—it does **not** replace human judgment or comprehensive due diligence. Every answer must be verified against the cited source documents. This is an analytical aid, not a decision-making system.

1. **Compliance Auditor** - Check documents against GDPR, HIPAA, and other regulatory frameworks

2. **Financial Statement Analyst** - Analyze financial statements, calculate ratios, detect anomalies---



### 🤖 Multi-Agent Architecture## 🎬 Demo

- **Orchestrator Agent** - Intelligently routes queries to specialized agents

- **Ingestor Agent** - Handles document upload, parsing, and indexing[![Watch Demo](https://img.shields.io/badge/▶️-Watch%20Demo-red?style=for-the-badge&logo=youtube)](https://youtu.be/QfwF3Uh10PY)

- **Compliance Auditor Agent** - Performs regulatory compliance checks

- **Financial Analyst Agent** - Conducts financial statement analysisNote: Demo video includes all features as of October 5th, 2025



### 📚 Shared Data Room + RAG---

- **Vector Store**: FAISS for semantic search

- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)## � Use Cases We Cover

- **Chunking**: 512-1024 tokens with 64-token overlap

- **Metadata DB**: SQLite for document and chunk metadata**What This Tool Does:**

- **MMR Search**: Maximal Marginal Relevance for diverse results

1. **10-Q/10-K Report Analysis**

### 📄 Document Support   - Extracts 39 financial fields (revenue, EBITDA, debt, margins, cash flow, etc.)

- PDF, DOCX, XLSX, TXT   - Computes 5 financial ratios (D/E, net margin, ROE, debt coverage)

- Automatic parsing and chunking   - Retrieves specific sections with citations (document name + chunk location)

- Page-level and section-level tracking   - Investment Committee Memo Generation

- Full-text search with citations

2. **CIM Review**

## 🚀 Quick Start   - Extracts market size, growth rates, customer concentration

   - Finds operational KPIs (CAC, LTV, churn, market share)

### Prerequisites   - Searches across multiple sections with semantic matching

- Python 3.11+ (currently using 3.13)

- Unsiloed AI API key3. **Contract Search & Extraction**

   - Locates change-of-control clauses

### Installation   - Finds assignment provisions and key dates

   - Returns exact document location with page/chunk reference

1. **Clone and navigate to the repository**

```bash4. **Portfolio Dataroom Analysis**

cd /path/to/mna-agent   - Batch processes multiple documents

```   - Cross-document question answering

   - Tracks citations across entire dataroom

2. **Create and activate virtual environment**

```bash5. **Risk Factor Identification**

python3 -m venv venv   - Extracts customer concentration, regulatory risks, litigation

source venv/bin/activate  # On macOS/Linux   - Flags threshold violations (high debt, low margins)

# or   - Provides cited evidence for each finding

.\venv\Scripts\activate  # On Windows

```**What This Tool Does NOT Do:**

- ❌ Full document summarization (use structured data store for summaries)

3. **Install dependencies**- ❌ Period-over-period trend analysis (single snapshot only)

```bash- ❌ Replace analyst judgment or comprehensive due diligence

pip install -r requirements.txt- ❌ Legal contract analysis or advice

```

---

4. **Configure environment**

```bash## 🏗️ Architecture

cp .env.example .env

# Edit .env and add your UNSILOED_API_KEY![Architecture Diagram](./docs/architecture.png)

```

### Data Flow

### Running the Platform

Upload sends PDFs to **LandingAI ADE** for parsing and structured field extraction (39 fields). **Marker** converts PDFs to markdown. **Pathway** normalizes extracted data and computes financial metrics. Text is chunked (1000 chars, 200 overlap) and indexed with **semantic embeddings** (sentence-transformers). Chat queries read from this indexed store: Gemini decomposes questions into sub-queries, **hybrid RAG** (70% semantic, 30% keyword) retrieves relevant chunks per sub-query, and Gemini synthesizes answers from structured data + retrieved spans. All citations include document name, chunk index, and sub-query attribution.

#### Start Backend (FastAPI)

```bash---

# Option 1: Using uvicorn directly

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000## Tech Stack



# Option 2: Using Python**Frontend:**

python -m app.main- Next.js 14 + React 19 + TypeScript

```- Tailwind CSS + shadcn/ui components

- Lucide Icons

The API will be available at `http://localhost:8000`

**Backend:**

#### Start Frontend (Streamlit)- FastAPI + SQLModel (SQLite)

In a new terminal:- **LandingAI ADE** – PDF parsing + 39-field structured extraction

```bash- **Marker** – PDF to Markdown conversion

source venv/bin/activate- **Pathway** – Data normalization + financial ratio computation

streamlit run frontend.py- **sentence-transformers** – Semantic embeddings (all-MiniLM-L6-v2, 384-dim)

```- **Google Gemini AI** (`gemini-2.5-flash`) – Query decomposition + answer synthesis

- **ReportLab** – PDF export

The UI will open in your browser at `http://localhost:8501`

**RAG System:**

## 📖 Usage- Hybrid indexing (semantic + keyword)

- Multi-query decomposition

### 1. Upload Documents (Data Room)- Citation tracking with sub-query attribution

- Navigate to the **Data Room** tab- JSON-based index storage (`pathway_index/*.json`)

- Upload PDF, DOCX, XLSX, or TXT files

- Click "Upload & Ingest" to process the document---

- The system will:

  - Parse the document## Architecture & Data Flow

  - Split into chunks (512 tokens, 64 overlap)

  - Generate embeddings### **Upload Pipeline**

  - Store in vector database```

User uploads PDF

### 2. Compliance Analysis    ↓

- Go to the **Compliance** tabSave to ./data_rooms/{task_id}/{filename}

- Enter your compliance question, e.g.:    ↓

  - "Is this privacy policy GDPR compliant?"Parse with Marker → Markdown text

  - "Check HIPAA compliance for patient data handling"    ↓

- Select framework (GDPR, HIPAA, or General)Extract with LandingAI ADE → 39 fields (JSON)

- Get detailed analysis with:    ↓

  - Risk score (0-100)Compute metrics with Pathway → 5 ratios

  - Clause hits and gaps    ↓

  - Specific recommendationsGenerate rule-based insights → ⚠️/✅ flags

  - Document citations    ↓

Index for RAG:

### 3. Financial Analysis  • Chunk text (1000 chars, 200 overlap)

- Go to the **Financials** tab  • Generate embeddings (all-MiniLM-L6-v2)

- Enter your financial query, e.g.:  • Save to pathway_index/{task_id}_index.json

  - "Calculate profitability ratios for Q4 2024"    ↓

  - "Show year-over-year revenue growth"Store in SQLite:

  - "Detect anomalies in the financial statements"  • documents table: filename, filepath, markdown, extraction_json (39 fields)

- Select analysis type:```

  - **General** - Comprehensive analysis

  - **Ratios** - ROE, ROA, margins, D/E, etc.### **Chat Pipeline (Multi-Query RAG)**

  - **YoY** - Year-over-year trends```

  - **Forecast** - Quick projectionsUser asks: "What are the financial risks?"

  - **Anomaly** - Red flag detection    ↓

- View metrics, insights, and recommendationsSave question to chat_messages (status=pending)

    ↓

## 🔌 API Endpoints[BACKGROUND TASK]

    ↓

### Document ManagementLoad structured data from SQL (39 fields)

- `POST /upload` - Upload a document    ↓

- `POST /ingest?filename={name}` - Ingest uploaded documentCompute metrics with Pathway (5 ratios)

- `GET /documents` - List all documents    ↓

- `GET /documents/{doc_id}` - Get document detailsGenerate insights (threshold rules)

- `DELETE /documents/{doc_id}` - Delete document    ↓

Multi-Query RAG:

### Query & Search  1. Decompose query with Gemini → 3-5 sub-queries

- `POST /ask` - Ask a question (routes to appropriate agent)     ["What is debt ratio?", "What are liquidity risks?", "What regulatory issues?"]

  ```json  

  {  2. For EACH sub-query:

    "query": "Is this GDPR compliant?",     • Load RAG index (pathway_index/{task_id}_index.json)

    "app": "compliance",  // or "financials"     • Semantic search: cosine similarity (70%)

    "framework": "gdpr",     • Keyword search: term frequency (30%)

    "k": 8     • Return top 5 chunks with metadata

  }  

  ```  3. Collect citations:

- `GET /search?query={q}&k={n}` - Search documents     [{document: "10-Q.pdf", page: "Chunk 5", sub_query: "What is debt ratio?", ...}]

  

### Platform  4. Synthesize with Gemini:

- `GET /` - API info     • Structured data (39 fields)

- `GET /stats` - Platform statistics     • Computed metrics (5 ratios)

     • Rule insights

## 🏗️ Architecture     • Retrieved chunks (grouped by sub-query)

     ↓

```     Comprehensive answer in plain text

mna-agent/    ↓

├── app/Save to chat_messages:

│   ├── main.py              # FastAPI application  • content: answer text

│   ├── config.py            # Configuration settings  • reasoning_log: {sub_queries: [...], insights: [...]}

│   ├── database.py          # SQLite metadata DB  • citations: [{document, page, sub_query, index}]

│   ├── unsiloed_client.py   # Unsiloed AI client  • status: "done"

│   ├── agents/    ↓

│   │   ├── base_agent.pyFrontend displays:

│   │   ├── orchestrator.py  • Answer text

│   │   ├── ingestor.py  • ▸ Analyzed via N queries (collapsible)

│   │   ├── compliance_auditor.py  • 📄 Sources: [doc1.pdf] [doc2.pdf] (pills)

│   │   └── fin_analyst.py```

│   └── rag/

│       ├── ingest.py         # Document parsing & chunking

│       ├── vector_store.py   # FAISS vector store---

│       ├── search.py         # Search engine

│       └── context_builder.py## Models & APIs Used

├── data/                     # Uploaded documents

├── index/                    # FAISS index + metadata.db| Service | Purpose | Cost |

├── rules/                    # Compliance rule templates|---------|---------|------|

│   ├── gdpr.json| **LandingAI ADE** | PDF → Markdown + structured field extraction | Pay-per-document |

│   └── hipaa.json| **Google Gemini AI** | Natural language summary generation | Free tier: 15 req/min |

├── frontend.py               # Streamlit UI| **Pathway** | Data normalization and metric computation | Free (local library) |

├── requirements.txt

└── .env

```---



## 🧠 Agent Details## Installation



### Orchestrator Agent### Prerequisites

- Routes queries to appropriate specialized agent- Node.js 18+

- Auto-detects query type (compliance vs financial)- Python 3.10+

- Coordinates multi-agent workflows- API keys: [Google Gemini](https://makersuite.google.com/app/apikey) and [LandingAI](https://landing.ai/)



### Ingestor Agent### Backend Setup

- Parses documents (PDF, DOCX, XLSX, TXT)

- Chunks text with overlap```bash

- Generates embeddingscd backend

- Stores in vector DB and metadata DBpython -m venv venv



### Compliance Auditor Agent# Windows

- Checks documents against regulatory frameworks.\venv\Scripts\activate

- Identifies clause hits and gaps# macOS/Linux

- Calculates risk scoressource venv/bin/activate

- Provides remediation recommendations

- Supports: GDPR, HIPAA (extensible to other frameworks)pip install -r requirements.txt

```

### Financial Analyst Agent

- Extracts financial metrics from statementsCreate `backend/.env`:

- Calculates ratios (ROE, ROA, margins, D/E, etc.)```env

- Performs YoY and LTM analysis#Enter your Gemini API key

- Detects anomalies and trendsGEMINI_API_KEY=your_gemini_api_key

- Generates forecasts

#Enter your Landing AI API key

## 🔧 ConfigurationLANDINGAI_API_KEY=your_landingai_api_key

```

Edit `.env` to customize:

Run backend:

```env```bash

UNSILOED_API_KEY=your_api_key_hereuvicorn main:app --reload --port 8000

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2```

CHUNK_SIZE=512

CHUNK_OVERLAP=64Backend: `http://localhost:8000` | API docs: `http://localhost:8000/docs`

VECTOR_DB_TYPE=faiss

DATA_DIR=./data---

INDEX_DIR=./index

RULES_DIR=./rules### Frontend Setup

```

```bash

## 📝 Compliance Rulescd frontend

pnpm install  # or npm install

Compliance rules are stored in `rules/` as JSON files:pnpm dev      # or npm run dev

- `gdpr.json` - GDPR Articles 5-49```

- `hipaa.json` - HIPAA Privacy, Security, and Breach Notification Rules

Frontend: `http://localhost:3000`

To add a new framework:

1. Create `rules/{framework}.json`---

2. Follow the structure:

```json## How to Use

[

  {1. **Create Dataroom** – Click "New Dataroom" in sidebar

    "name": "Rule Name",2. **Upload PDF** – Must contain at least Revenue, Debt, and Equity fields

    "description": "Rule description",3. **View Insights** – Red flags popup shows leverage/liquidity warnings

    "requirements": ["req1", "req2"],4. **Ask Questions** – Type in chat (e.g., "What's the debt-to-equity ratio?")

    "severity": "low|medium|high|critical"5. **Export Memo** – Click "View Summary" → "Export to PDF"

  }

]---

```

## Project Structure

## 🛠️ Development

```

### Run Testsbackend/

```bash  ├── main.py              # FastAPI app

pytest tests/  ├── database.py          # SQLite setup

```  ├── models.py            # Task, Document, ChatMessage, Memo schemas

  ├── routes/

### Format Code  │   ├── tasks.py         # Dataroom CRUD

```bash  │   ├── documents.py     # Upload → ADE → Pathway pipeline

black app/  │   ├── chat.py          # Gemini chat with structured metrics

```  │   └── memo.py          # PDF export

  └── services/

### Type Checking      ├── landing_ai.py    # ADE API client

```bash      ├── pathway_client.py # Data normalization + ratio computation

mypy app/      ├── finance_logic.py  # Rule-based insight generation

```      └── gemini_client.py  # Gemini API wrapper



## 🔒 Security Notesfrontend/

  ├── app/                 # Next.js pages

- Store your `UNSILOED_API_KEY` securely in `.env` (not in git)  ├── components/          # React components

- The `.env` file is in `.gitignore` by default  │   ├── chat-interface.tsx

- Use HTTPS in production  │   ├── dataroom-sidebar.tsx

- Implement authentication for production deployments  │   └── upload-modal.tsx

  └── lib/api.ts           # API client

## 📊 Tech Stack```



- **Backend**: FastAPI, Python 3.13## License

- **Frontend**: Streamlit, Plotly

- **AI/LLM**: Unsiloed AI (OpenAI-compatible)MIT License

- **Vector Store**: FAISS

- **Embeddings**: Sentence Transformers

- **Database**: SQLite (aiosqlite)
- **Document Processing**: PyPDF2, python-docx, openpyxl, pandas

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

See LICENSE file

## 🙏 Acknowledgments

- Original repo: [manuvikash/mna-agent](https://github.com/manuvikash/mna-agent)
- Powered by Unsiloed AI
- Built for YC application

---

**Questions?** Open an issue or contact the team.
