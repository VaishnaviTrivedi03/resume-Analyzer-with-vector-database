"""
Complete Working Example:
- Reads resumes from a folder
- Generates embeddings using Google Gemini
- Stores and indexes resumes using Endee Vector Database (via REST API)
- Ranks resumes by similarity to a Job Description
- Generates HR remarks and improvement suggestions via Google Generative AI

Before running:
1. pip install -r requirements.txt
2. Replace the paths (resume_dir, etc.) with your own.
3. Set your GenAI API key properly.
4. Ensure Endee is running (e.g., via Docker) OR set `USE_MOCK_DB = True` for a demo.
"""

import os
import requests
import json
import warnings
import pandas as pd
import google.generativeai as genai
import numpy as np

# ---------------------------
#   Suppress Warnings
# ---------------------------
warnings.filterwarnings("ignore")

# =============================================================================
#   Configuration and Setup
# =============================================================================

# Securely load the Gemini API key
GENIUS_API_KEY = "AIzaSyBWf9DqAOLq26z1IxV0gb4u1ZTkcwpnigM"  # Replace with your actual key
if not GENIUS_API_KEY:
    raise ValueError("Please set the 'GENIUS_API_KEY' environment variable or your API key.")

genai.configure(api_key=GENIUS_API_KEY)

# Define the Gemini model
model_name = 'gemini-1.5-flash'
embedding_model = 'models/embedding-001'

# Endee Configuration
ENDEE_API_URL = "http://localhost:8080/api/v1" # Adjust port/path as needed based on Endee docs
USE_MOCK_DB = True # Set to False if you have a running Endee instance

# =============================================================================
#   Endee Client Wrapper (REST API)
# =============================================================================

class EndeeClient:
    def __init__(self, base_url, mock=False):
        self.base_url = base_url.rstrip('/')
        self.mock = mock
        self.mock_data = {} # {collection_name: [{'id':..., 'vector':..., 'metadata':...}]}
        if not self.mock:
            print(f"Connecting to Endee at {self.base_url}...")

    def create_collection(self, name, dimension):
        if self.mock:
            self.mock_data[name] = []
            print(f"[MOCK] Created collection '{name}' with dimension {dimension}")
            return True
        
        try:
            # Assuming standard REST creation endpoint, e.g. POST /collections
            # Modify exact payload structure based on Endee API docs
            payload = {"name": name, "dimension": dimension, "metric": "cosine"} 
            response = requests.post(f"{self.base_url}/collections", json=payload)
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Error creating collection: {e}")
            return False

    def insert(self, collection_name, vector, id, metadata=None):
        if self.mock:
            if collection_name not in self.mock_data:
                self.mock_data[collection_name] = []
            self.mock_data[collection_name].append({
                "id": id,
                "vector": vector,
                "metadata": metadata or {}
            })
            return True

        try:
            # Assuming POST /collections/{name}/insert
            payload = {
                "vectors": [vector],
                "ids": [id],
                "metadata": [metadata] if metadata else [{}]
            }
            response = requests.post(f"{self.base_url}/collections/{collection_name}/insert", json=payload)
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Error inserting vector: {e}")
            return False

    def search(self, collection_name, vector, limit=10):
        if self.mock:
            # Perform simple cosine similarity search in memory
            data = self.mock_data.get(collection_name, [])
            results = []
            q_vec = np.array(vector)
            norm_q = np.linalg.norm(q_vec)
            
            for item in data:
                d_vec = np.array(item['vector'])
                norm_d = np.linalg.norm(d_vec)
                if norm_q == 0 or norm_d == 0:
                    score = 0
                else:
                    score = float(np.dot(q_vec, d_vec) / (norm_q * norm_d))
                
                results.append({
                    "id": item['id'],
                    "score": score,
                    "metadata": item['metadata']
                })
            
            # Sort by score desc
            results.sort(key=lambda x: x['score'], reverse=True)
            return results[:limit]

        try:
            # Assuming POST /collections/{name}/search
            payload = {
                "vector": vector,
                "top_k": limit
            }
            response = requests.post(f"{self.base_url}/collections/{collection_name}/search", json=payload)
            response.raise_for_status()
            # Adapt response parsing to Endee's actual format
            return response.json().get('results', [])
        except requests.RequestException as e:
            print(f"Error searching: {e}")
            return []

# Initialize Client
db = EndeeClient(ENDEE_API_URL, mock=USE_MOCK_DB)

# =============================================================================
#   File Reading Functions
# =============================================================================
try:
    import PyPDF2
except ImportError:
    pass

try:
    import docx
except ImportError:
    pass

def read_resume_file(filepath: str) -> str:
    """Reads a resume file (PDF, DOCX, or TXT) and returns its textual content."""
    ext = os.path.splitext(filepath)[1].lower()
    text = ""
    try:
        if ext == ".pdf":
            with open(filepath, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        elif ext == ".docx":
            doc = docx.Document(filepath)
            for para in doc.paragraphs:
                text += para.text + "\n"
        elif ext == ".txt":
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
        else:
            print(f"Unsupported file extension {ext} for file {filepath}. Skipping...")
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
    return text.strip()

def get_embedding(text):
    """Generates embedding for the given text using Gemini."""
    try:
        result = genai.embed_content(
            model=embedding_model,
            content=text,
            task_type="retrieval_document",
            title="Resume"
        )
        return result['embedding']
    except Exception as e:
        print(f"Error embedding text: {e}")
        # Return a dummy vector if embedding fails (for robust demo flow)
        return [0.0] * 768

def get_query_embedding(text):
    """Generates embedding for the query (JD) using Gemini."""
    try:
        result = genai.embed_content(
            model=embedding_model,
            content=text,
            task_type="retrieval_query"
        )
        return result['embedding']
    except Exception as e:
        print(f"Error embedding query: {e}")
        return [0.0] * 768

# =============================================================================
#   Load Resumes and Store in Endee
# =============================================================================

resume_dir = r"C:\Users\Vaishnavi K Trivedi\OneDrive\Desktop\Research AI\resumes"  # <-- Update this path!
resumes = {}

collection_name = "resumes_collection"
db.create_collection(collection_name, dimension=768)

print("Loading and embedding resumes...")
if not os.path.exists(resume_dir):
    print(f"Warning: Directory {resume_dir} not found. Using dummy data for demonstration.")
    # Dummy data
    resumes["dummy_resume_1.txt"] = "Experienced Software Engineer with Python and Machine Learning skills."
    db.insert(collection_name, get_embedding(resumes["dummy_resume_1.txt"]), "dummy_resume_1.txt", {"content": "..."})
else:
    for file in os.listdir(resume_dir):
        filepath = os.path.join(resume_dir, file)
        if os.path.isfile(filepath) and file.lower().endswith((".pdf", ".docx", ".txt")):
            content = read_resume_file(filepath)
            if content:
                resumes[file] = content
                embedding = get_embedding(content)
                db.insert(
                    collection_name=collection_name,
                    vector=embedding,
                    id=file,
                    metadata={"filename": file, "content": content[:500]}
                )

print(f"Indexed {len(resumes)} resumes.")

# =============================================================================
#   Job Description & Search
# =============================================================================

jd_text = """
We are looking for a Software Engineer with experience in Python, machine learning, and data analysis.
The candidate should be proficient in developing scalable applications, have a strong understanding of algorithms,
and possess excellent problem-solving skills. Familiarity with cloud platforms such as AWS or Azure is a plus.
"""

print("Processing Job Description...")
jd_embedding = get_query_embedding(jd_text)

print("Searching for matches...")
results = db.search(
    collection_name=collection_name,
    vector=jd_embedding,
    limit=len(resumes)
)

ranked_data = []
for res in results:
    file_id = res['id']
    score = res['score']
    # If using mock, 'content' might not be in metadata if we just stored snippets, 
    # but we have the 'resumes' dict
    full_content = resumes.get(file_id, "")
    
    ranked_data.append({
        'Resume': file_id,
        'Similarity_Score': score,
        'Content': full_content
    })

if not ranked_data:
    print("No matches found.")
    df = pd.DataFrame(columns=['Rank', 'Resume', 'Similarity_Score'])
else:
    df = pd.DataFrame(ranked_data)
    df = df.sort_values(by='Similarity_Score', ascending=False).reset_index(drop=True)
    df['Rank'] = df.index + 1

    print("\n### Ranked Resumes:")
    print(df[['Rank', 'Resume', 'Similarity_Score']].to_markdown(index=False))

# =============================================================================
#   AI Explanation Generation Functions
# =============================================================================

def generate_ai_explanation(resume_name, rank, score, resume_content, jd_text):
    prompt = f"""
    You are an experienced HR analyst. Evaluate the alignment of a candidate's resume with the Job Description.

    **Job Description**:
    {jd_text}

    **Candidate Resume (Snippet/Content)**:
    {resume_content[:2000]}... (truncated)

    **Metrics**:
    - Rank: #{rank}
    - Similarity Score: {score:.4f}

    **Instructions**:
    Provide a professional explanation for why this resume looks relevant (or not).
    Highlight matching skills (e.g., Python, ML) and identifying any gaps.
    """
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Error: {e}"

def generate_improvement_suggestions(resume_name, resume_content, jd_text):
    prompt = f"""
    You are a career consultant. Provide feedback to the job seeker.

    **Job Description**:
    {jd_text}

    **Candidate Resume**:
    {resume_content[:2000]}... (truncated)

    **Instructions**:
    Provide a numbered list of actionable suggestions to improve the resume's alignment with the JD.
    Focus on missing keywords, formatting, or highlighting specific experiences.
    """
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Error: {e}"

# =============================================================================
#   Generate Final Tables
# =============================================================================

hr_table_data = []
applicant_table_data = []

print("\nGenerating AI Insights...")
if not df.empty:
    for idx, row in df.iterrows():
        resume_name = row['Resume']
        hr_explanation = generate_ai_explanation(
            resume_name, row['Rank'], row['Similarity_Score'], row['Content'], jd_text
        )
        hr_table_data.append({
            "Resume": resume_name,
            "Rank": row['Rank'],
            "Similarity Score": f"{row['Similarity_Score']:.4f}",
            "HR Remarks": hr_explanation
        })

        suggestion = generate_improvement_suggestions(
            resume_name, row['Content'], jd_text
        )
        applicant_table_data.append({
            "Resume": resume_name,
            "Improvement Recommendations": suggestion
        })

    hr_table = pd.DataFrame(hr_table_data)
    applicant_table = pd.DataFrame(applicant_table_data)

    print("\n### HR Table: Professional Remarks")
    print(hr_table[['Resume', 'Rank', 'Similarity Score', 'HR Remarks']].to_markdown(index=False))

    print("\n### Applicant Table: Improvement Suggestions")
    print(applicant_table[['Resume', 'Improvement Recommendations']].to_markdown(index=False))
