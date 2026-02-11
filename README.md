# Intelligent Resume Analysis with Endee Vector Database

This project implements an advanced resume analysis and ranking system using the **Endee Vector Database** for efficient vector operations. It demonstrates a practical AI/ML use case (Semantic Search and RAG) by generating embeddings, performing vector similarity search, and generating insights with Google Gemini.

## Features

- **High-Performance Vector Search**: Leverages Endee (via REST API) for fast similarity matching of resumes against job descriptions.
- **AI-Powered Embeddings**: Uses Google Gemini (`embedding-001`) to create semantic vectors.
- **RAG Implementation**: Retrieves relevant resume content based on vector queries and augments the generation of HR remarks.
- **Format Support**: Supports PDF, DOCX, and TXT files.

## Project Structure

- `projectresume.py`: Main script containing the logic for embedding generation, vector database interaction, and AI insight generation.
- `requirements.txt`: Python dependencies.
- `README.md`: Project documentation.

## Setup

### 1. Requirements
- Python 3.8+
- [Endee Vector Database](https://github.com/EndeeLabs/endee) (Running via Docker or built from source)
- Google Gemini API Key

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Endee Vector Database
You need a running instance of Endee. The easiest way is via Docker:
```bash
# Example command (adjust based on official Endee docs)
docker run -d -p 8080:8080 endeelabs/endee
```
*Note: If you cannot run Endee locally, the script includes a `USE_MOCK_DB` flag to demonstrate the logic using an in-memory simulation.*

### 4. Configuration
Open `projectresume.py` and:
- Set `GENIUS_API_KEY` to your Google API key.
- Set `ENDEE_API_URL` to your Endee instance URL (default: `http://localhost:8080/api/v1`).
- Set `USE_MOCK_DB = False` to connect to the real database.

## Usage

1. Place candidate resumes in a folder (e.g., `resumes/`).
2. Update the `resume_dir` path in the script.
3. Run the analysis:
   ```bash
   python projectresume.py
   ```

## Output
The script will output:
1. **Ranked Resumes Table**: Candidates sorted by relevance to the Job Description.
2. **HR Remarks**: Professional analysis of each candidate's fit.
3. **improvement Suggestions**: Actionable advice for candidates.

## Why Endee?
Endee utilizes a specialized **Vector Graph Engine** to provide low latency and high scalability, making it ideal for real-time AI applications like recruitment filtering systems.
