# 🧠 AI-Powered Resume Analyzer with Endee Vector Database

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Endee](https://img.shields.io/badge/Vector%20DB-Endee-green)](https://github.com/EndeeLabs/endee)
[![Gemini](https://img.shields.io/badge/AI-Google%20Gemini-orange)](https://ai.google.dev/)

> **A Next-Generation Recruitment Tool**: Automate resume screening with high-performance vector search and generative AI insights.

---

## 📖 Table of Contents
- [Overview](#-overview)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [Getting Started](#-getting-started)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Why Endee?](#-why-endee)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🚀 Overview

The **Resume Analyzer** is an intelligent system designed to streamline the hiring process. By leveraging the **Endee Vector Database**, it performs semantic matching between resumes and job descriptions (JDs) at lightning speed. Unlike traditional keyword matching, this system understands context using advanced embedding models from **Google Gemini**, providing HR professionals with ranked candidates and AI-generated feedback.

---

## ✨ Key Features

- **🔍 Semantic Vector Search**: Uses advanced embeddings to find the most relevant candidates, even if they don't use the exact keywords.
- **⚡ High-Performance Indexing**: Powered by **Endee**, a specialized vector database built for speed and scalability.
- **🤖 GenAI Insights**: automatically generates:
    - **HR Validation**: Explains *why* a candidate is a good fit.
    - **Candidate Feedback**: Offers actionable advice for applicants to improve their resumes.
- **� Multi-Format Support**: seamlessly processes `PDF`, `DOCX`, and `TXT` files.
- **🛠️ Self-Contained Demo**: Includes a "Mock Mode" for testing logic without a live database server.

---

## 🛠 Technology Stack

- **Core Language**: Python 3.9+
- **Vector Database**: [Endee](https://github.com/EndeeLabs/endee) (via custom REST API wrapper)
- **AI/LLM**: Google Gemini (`germini-1.5-flash` & `embedding-001`)
- **Data Processing**: Pandas, NumPy
- **Document Parsing**: PyPDF2, python-docx

---

## 🏗 System Architecture

```mermaid
graph TD
    A[📂 Resume Files] -->|Parse Text| B(📄 Text Extraction)
    B -->|Generate Embedding| C{🧠 Google Gemini API}
    C -->|Vector (768d)| D[(🗄️ Endee Vector DB)]
    
    E[📝 Job Description] -->|Generate Embedding| C
    E -->|Search Query| D
    
    D -->|Ranked Results| F[📊 Analysis Engine]
    F -->|Generate Insights| C
    C -->|HR Remarks & Suggestions| G[📤 Final Report]
```

---

## 🏁 Getting Started

### Prerequisites

- Python 3.8 or higher installed.
- Docker (recommended for running Endee).
- A [Google AI Studio](https://aistudio.google.com/) API Key.

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/VaishnaviTrivedi03/resume-Analyzer-with-vector-database.git
   cd resume-Analyzer-with-vector-database
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   Open `projectresume.py` and set your API key:
   ```python
   GENIUS_API_KEY = "YOUR_GOOGLE_GEMINI_API_KEY"
   ```

4. **Start Endee Vector Database**
   Run Endee using Docker:
   ```bash
   docker run -d -p 8080:8080 endeelabs/endee
   ```
   *Note: If you cannot run Docker, set `USE_MOCK_DB = True` in `projectresume.py` to use the in-memory simulation.*

---

## 🖥 Usage

1. **Add Resumes**: Create a folder named `resumes` in the project root and add `PDF`, `DOCX`, or `TXT` resume files.
2. **Update Path**: Ensure the `resume_dir` variable in `projectresume.py` points to your folder.
3. **Run the Analysis**:
   ```bash
   python projectresume.py
   ```

### Application Output
The system will display a ranked table of candidates followed by detailed AI insights:

| Rank | Resume | Similarity Score |
| :--- | :--- | :--- |
| 1 | `john_doe_cv.pdf` | 0.8921 |
| 2 | `jane_smith.docx` | 0.7654 |

**HR Remarks:**
> "Candidate demonstrates strong alignment with the Senior Engineer role, particularly in Python architecture..."

---

## 📂 Project Structure

```
resume-Analyzer-with-vector-database/
├── resumes/                 # Folder for candidate resumes
├── projectresume.py         # Main application logic
├── requirements.txt         # Python dependencies
├── README.md                # Project documentation
├── .gitignore               # Git ignore rules
```

---

## ❓ Why Endee?

We chose **Endee** for this project because it is an open-source, high-performance vector database designed for modern AI workloads. Its **Vector Graph Engine** allows for:
- **Low Latency**: Sub-millisecond search times.
- **high Throughput**: Handles thousands of queries per second.
- **Simplicity**: Easy to integrate via REST API without complex client overhead.

---

## 🤝 Contributing

Contributions are welcome! Please fork the repository and create a Pull Request with your improvements.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## � License

Distributed under the MIT License. See `LICENSE` for more information.
