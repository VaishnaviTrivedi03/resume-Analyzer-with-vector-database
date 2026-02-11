# Intelligent Resume Analysis with Endee Vector Database

This project implements an advanced resume analysis and ranking system. It leverages the **Endee Vector Database** for high-performance vector storage and similarity search, and **Google Gemini** for embedding generation and intelligent insights.

## Features

- **Endee Vector Database**: Uses Endee (via `pyenvector`) to store resume embeddings efficiently and perform fast similarity searches.
- **AI-Powered Matching**: Generates semantic embeddings for resumes and job descriptions using Google Gemini.
- **Intelligent Ranking**: Ranks candidates based on semantic similarity to the job description.
- **Automated Insights**: Generates professional HR remarks and personalized improvement suggestions for candidates using Generative AI.
- **Format Support**: Supports PDF, DOCX, and TXT resume formats.

## Why Endee?

Endee is chosen for this project because of its:
- **Speed**: High-performance vector search capabilities.
- **Scalability**: Designed to handle large scale vector datasets.
- **Simplicity**: Easy to integrate python client (`pyenvector`).

## Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/Resume-Analysis-Endee.git
   cd Resume-Analysis-Endee
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set API Key**:
   Open `projectresume.py` and set your `GENIUS_API_KEY` (Google Gemini API Key). 
   *Recommended: Use environment variables.*

4. **Update Paths**:
   Update the `resume_dir` path in `projectresume.py` to point to your local folder containing resumes.

## Usage

Run the main script:
```bash
python projectresume.py
```

The script will:
1. Load resumes from the specified directory.
2. Generate embeddings for each resume.
3. Index them in the Endee Vector Database.
4. Compare them against the defined Job Description.
5. Output ranked results, HR remarks, and improvement suggestions in the console (Markdown format).

## Requirements

- Python 3.8+
- Endee (`pyenvector`)
- Google Generative AI (`google-generativeai`)
- Pandas
- PyPDF2
- python-docx
