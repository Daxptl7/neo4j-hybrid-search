# Neo4j Hybrid Search

A small Python project that demonstrates **hybrid search** with Neo4j by combining:

- **Vector search** using sentence embeddings
- **Keyword search** using Neo4j full-text indexes
- **Rank fusion** using Reciprocal Rank Fusion (RRF)

The project ingests a few sample study materials into Neo4j, generates embeddings with `sentence-transformers`, and runs hybrid queries against both a vector index and a full-text index.

## Features

- Create Neo4j vector and full-text indexes
- Generate embeddings with `all-MiniLM-L6-v2`
- Ingest sample documents into Neo4j
- Run hybrid search that merges semantic and keyword results
- Print ranked results with combined scores

## Project Structure

- `app.py` - loads environment variables, connects to Neo4j, and initializes the embedding model
- `ingest.py` - creates indexes and loads sample study materials into Neo4j
- `search.py` - runs hybrid search queries and prints the top results
- `requirements.txt` - Python dependencies
- `.env` - local environment variables for Neo4j credentials

## Requirements

- Python 3.10+
- A Neo4j database with support for vector and full-text indexes
- The `all-MiniLM-L6-v2` sentence transformer model

## Installation

Clone the repository and install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file with your Neo4j connection details:

```env
NEO4J_URI=neo4j+s://your-neo4j-host
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
```

## Usage

### 1) Initialize the connection and model

Run the app bootstrap script:

```bash
python app.py
```

### 2) Create indexes and ingest sample data

```bash
python ingest.py
```

This will:

- create a vector index named `document_vector`
- create a full-text index named `document_keyword`
- insert sample `StudyMaterial` nodes with embeddings

### 3) Run hybrid search

```bash
python search.py
```

The search script will run example queries such as:

- `how to compress data or keep arrays sorted`
- `WebRTC video streaming`

and return the most relevant documents.

## How Hybrid Search Works

The search pipeline combines two retrieval methods:

1. **Vector retrieval** — finds semantically similar documents using the query embedding
2. **Full-text retrieval** — finds documents matching important keywords
3. **Rank fusion** — merges both result sets using RRF so both semantic and lexical matches contribute to the final score

## Notes

- The sample dataset in `ingest.py` is intentionally small and meant for demonstration.
- The project expects Neo4j APOC procedures for `apoc.coll.union` and `apoc.coll.indexOf`.
- The current scripts are designed as a proof of concept and can be extended into a CLI, API, or web app.

## Troubleshooting

- If you see a connection error, verify `NEO4J_URI`, `NEO4J_USERNAME`, and `NEO4J_PASSWORD`.
- If index creation fails, make sure your Neo4j version supports vector indexes.
- The first model load may take a while because `sentence-transformers` downloads the embedding model.

## License

No license has been specified yet.
