
# EZMBAI

## RAG-Enhanced Intelligent Troubleshooting

**Meteorological Technical Support Assistant**

### 1. Project Overview

EZMBAI is an independent proof-of-concept designed to support
scientists, technical support engineers, software engineers
and system administrators working with meteorological data,
software and infrastructure.

The application combines Large Language Models (LLMs),
Retrieval-Augmented Generation (RAG), automated diagnostics
and interactive troubleshooting.

Its primary objective is to reduce the time required to
investigate technical incidents and provide structured,
source-supported troubleshooting recommendations.

### 2. Motivation

Meteorological data processing environments involve complex
software dependencies, heterogeneous data formats,
distributed infrastructure and specialised interfaces.

Technical incidents may involve multiple independent or
cascading failures.

EZMBAI demonstrates how artificial intelligence can assist
technical support teams in identifying potential root causes,
retrieving relevant documentation and developing systematic
diagnostic procedures.

The project is inspired by technical support requirements
associated with ECMWF-related technologies.

It is an independent prototype and is not an official
ECMWF product.

### 3. Core Features

- AI-assisted technical incident analysis
- Automated logfile diagnostics
- Error classification
- Potential root cause identification
- Retrieval-Augmented Generation
- Multi-query document retrieval
- Reciprocal Rank Fusion (RRF)
- Source references and documentation excerpts
- Interactive troubleshooting sessions
- Technical report generation
- Support session export
- Engineering dashboard
- Automated local quality assurance
- Basic credential masking
- Human-controlled diagnostic execution

### 4. Technical Architecture

```mermaid
flowchart TD
    A[User or Support Engineer] --> B[Streamlit Interface]
    B --> C[Diagnostics Engine]
    C --> D[Data Sanitisation]
    D --> E[Advanced Retrieval Engine]
    E --> F[ChromaDB Vector Database]
    G[Technical Documentation] --> H[Documentation Downloader]
    H --> I[Knowledge Ingestion]
    I --> F
    F --> E
    E --> J[Large Language Model]
    J --> K[Structured Technical Analysis]
    K --> L[Interactive Troubleshooting]
    K --> M[Technical Report]
    N[QA Evaluation] --> O[Engineering Dashboard]
```

### 5. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Operating System | Ubuntu Linux |
| User Interface | Streamlit |
| AI Integration | OpenAI API |
| Vector Database | ChromaDB |
| Retrieval Strategy | Multi-query RAG |
| Ranking Algorithm | Reciprocal Rank Fusion |
| Documentation Processing | Python, Requests, pypdf |
| Quality Assurance | Python-based evaluation |
| Version Control | Git |
| Infrastructure | Cloud-hosted Linux server |

### 6. Meteorological Technology Focus

The knowledge base focuses on technologies including:

- ECMWF Open Data
- Climate Data Store (CDS)
- ecCodes
- cfgrib
- GRIB and GRIB2
- BUFR
- NetCDF
- xarray
- earthkit
- Python data processing
- HTTP and API communication
- Linux infrastructure
- Network troubleshooting

### 7. Advanced Retrieval

The retrieval engine generates multiple search queries
from technical problem descriptions and detected errors.

Relevant documentation chunks are retrieved from the
vector database and combined using Reciprocal Rank Fusion.

This approach is intended to improve documentation coverage
when an incident contains multiple technical symptoms.

Retrieved documents are provided to the language model
as contextual evidence.

### 8. Knowledge Base Management

The documentation pipeline supports:

- Automated documentation downloads
- Source URL tracking
- SHA-256 checksums
- Download timestamps
- Document chunking
- Vector indexing
- Incremental knowledge updates
- Preservation of existing documents on download failure

Development snapshot, 27 November 2026:

- Technical documents: 39
- Indexed knowledge chunks: 1,788

### 9. Automated Diagnostics

The diagnostics engine identifies potential error categories
and extracts relevant information from technical logs.

Supported diagnostic scenarios include:

- Missing Python dependencies
- HTTP errors
- Authentication failures
- Network timeouts
- Permission errors
- Storage and memory errors
- Meteorological data processing errors
- Multiple simultaneous failures

Diagnostic classifications are treated as initial
indicators rather than confirmed root causes.

### 10. Interactive Troubleshooting

The interactive support interface is designed to allow
users to continue investigating an incident through
follow-up questions and additional diagnostic information.

Troubleshooting commands are recommendations only.

The application does not automatically execute commands
on production infrastructure.

### 11. Security and Data Privacy

The prototype includes:

- Environment-based API credential configuration
- Basic masking of recognised credential patterns
- User review of diagnostic data before submission
- Separation of application code and local data
- Git exclusions for credentials and local databases
- Human-controlled troubleshooting

Automated credential masking is not exhaustive.

Only synthetic or appropriately authorised and sanitised
technical data should be submitted to external AI services.

### 12. Quality Assurance

A local automated evaluation framework provides
repeatable checks for diagnostic and retrieval behaviour.

Development results, 27 November 2026:

| Metric | Result |
|---|---|
| Local test cases | 15 |
| Passed | 15 |
| Failed | 0 |
| Execution errors | 0 |
| Example multi-query retrieval time | 0.626 seconds |

The results represent the implemented local test criteria.

They do not establish comprehensive LLM accuracy,
production reliability or security certification.

### 13. Project Structure

```text
ezmbai/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── scripts/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── diagnostics.py
│   ├── download_docs.py
│   ├── evaluate.py
│   ├── ingest.py
│   └── retrieve.py
├── tests/
│   ├── __init__.py
│   └── test_cases.json
├── knowledge_base/
├── vector_db/
└── reports/
```

Local knowledge, database and report directories are
excluded from version control.

### 14. Installation

Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a local `.env` file containing:

```text
OPENAI_API_KEY=your_api_key_here
```

Never commit this file to version control.

Download and index the technical documentation:

```bash
python -m scripts.download_docs
python -m scripts.ingest
```

Run the local evaluation:

```bash
python -m scripts.evaluate
```

Start the application:

```bash
python -m streamlit run app.py \
    --server.address 127.0.0.1 \
    --server.port 8501 \
    --server.maxUploadSize 2
```

### 15. Current Limitations

- Prototype rather than production-ready software
- Limited evaluation dataset
- No comprehensive LLM accuracy benchmark
- Incomplete automated credential detection
- External AI service dependency
- No enterprise authentication or access management
- Technical recommendations require human verification

### 16. Development Roadmap

Future development may include:

- Expanded meteorological documentation
- GRIB and NetCDF file inspection
- Advanced semantic reranking
- Automated source citation validation
- Expert-reviewed knowledge management
- Incident ticket integration
- Multi-user support
- Role-based access control
- Extended security testing
- Containerised deployment
- Continuous integration and automated regression testing

### 17. Project Status

Independent research and engineering prototype.

Developed to demonstrate the practical application of
artificial intelligence, technical support engineering,
meteorological data technologies and knowledge management.

### 18. Author

Jens Babendererde

IT and Electrical Engineering  
Technical Support and Systems Integration  
Artificial Intelligence and Knowledge Management

Developed in November 2026.
