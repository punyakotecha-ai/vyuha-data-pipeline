# RAG Pipeline

## Overview
The RAG (Retrieval-Augmented Generation) pipeline is designed to facilitate the ingestion, processing, and storage of documents from various sources. This project utilizes FastAPI to create a web application that allows users to interact with the pipeline through defined API endpoints.

## Project Structure
```
rag-pipeline
├── src
│   ├── main.py                # Entry point of the FastAPI application
│   ├── ingestion               # Ingestion layer for document processing
│   │   ├── connectors          # Connectors for various data sources
│   │   │   ├── api.py         # API connector for fetching data
│   │   │   ├── web.py         # Web scraping connector
│   │   │   ├── rss.py         # RSS feed connector
│   │   │   └── pdf.py         # PDF document connector
│   │   ├── processors          # Document processing functions
│   │   │   ├── chunking.py     # Functions for chunking documents
│   │   │   └── hashing.py      # Functions for hashing documents
│   │   └── schema.py          # Standard Document Object schema
│   ├── storage                 # Storage layer for document vectors
│   │   ├── vectordb.py        # VectorDB interaction functions
│   ├── api                     # API routes for the FastAPI application
│   │   └── routes.py          # Route definitions for ingestion and processing
│   └── config.py              # Configuration settings for the application
├── requirements.txt            # Project dependencies
└── README.md                  # Project documentation
```

## Setup Instructions
1. Clone the repository:
   ```
   git clone <repository-url>
   cd rag-pipeline
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Run the FastAPI application:
   ```
   uvicorn src.main:app --reload
   ```

## Usage
- Access the API documentation at `http://localhost:8000/docs` after starting the server.
- Use the defined endpoints to ingest documents, process them, and store the results in the VectorDB.

## Contributing
Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.