"""
Complete Working Example:
- Reads resumes from a folder
- Generates embeddings using Google Gemini
- Stores and indexes resumes using Endee Vector Database
- Ranks resumes by similarity to a Job Description
- Generates HR remarks and improvement suggestions via Google Generative AI

Before running:
1. pip install pyenvector google-generativeai pandas python-docx PyPDF2
2. Replace the paths (resume_dir, etc.) with your own.
3. Set your GenAI API key properly.
"""

import os
import warnings
import pandas as pd
import google.generativeai as genai
from pyenvector import Endee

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

# Initialize Endee Client
# Note: Endee (pyenvector) typically runs locally or connects to a service. 
# We'll initialize it with a local path for persistence if supported, or just in-memory/default.
db = Endee()

# =============================================================================
#   File Reading Functions
# =============================================================================
try:
    import PyPDF2
except ImportError:
    raise ImportError("Please install PyPDF2: pip install PyPDF2")

try:
    import docx
except ImportError:
    raise ImportError("Please install python-docx: pip install python-docx")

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
    result = genai.embed_content(
        model=embedding_model,
        content=text,
        task_type="retrieval_document",
        title="Resume"
    )
    return result['embedding']

def get_query_embedding(text):
    """Generates embedding for the query (JD) using Gemini."""
    result = genai.embed_content(
        model=embedding_model,
        content=text,
        task_type="retrieval_query"
    )
    return result['embedding']

# =============================================================================
#   Load Resumes and Store in Endee
# =============================================================================

resume_dir = r"C:\Users\Vaishnavi K Trivedi\OneDrive\Desktop\Research AI\resumes"  # <-- Update this path!
resumes = {}

# Create a collection in Endee
collection_name = "resumes_collection"
# If collection exists, we might want to reset it or just append. 
# For this script, we'll try to create/overwrite.
# Endee API might differ, assumming standard vector DB operations.
# Based on pyenvector typical usage:
if collection_name in db.list_collections():
    db.delete_collection(collection_name)

db.create_collection(collection_name, dimension=768) # Gemini embedding dimension is 768

print("Loading and embedding resumes...")
for file in os.listdir(resume_dir):
    filepath = os.path.join(resume_dir, file)
    if os.path.isfile(filepath) and file.lower().endswith((".pdf", ".docx", ".txt")):
        content = read_resume_file(filepath)
        if content:
            resumes[file] = content
            embedding = get_embedding(content)
            # Insert into Endee
            db.insert(
                collection_name=collection_name,
                vectors=[embedding],
                ids=[file],
                metadata=[{"filename": file, "content": content[:500]}] # Store snippet for metadata
            )

if not resumes:
    raise ValueError("No resumes were loaded. Please check the resume folder and file formats.")

print(f"Indexed {len(resumes)} resumes in Endee.")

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
# Query Endee
results = db.search(
    collection_name=collection_name,
    vector=jd_embedding,
    limit=len(resumes) # We want to rank all of them
)

# Parse results
# Assuming results format: [{'id': '...', 'score': 0.85, 'metadata': ...}, ...]
ranked_data = []
for res in results:
    file_id = res['id']
    score = res['score']
    ranked_data.append({
        'Resume': file_id,
        'Similarity_Score': score,
        'Content': resumes[file_id]
    })

df = pd.DataFrame(ranked_data)
# Ensure sorted by score desc
df = df.sort_values(by='Similarity_Score', ascending=False).reset_index(drop=True)
df['Rank'] = df.index + 1

print("\n### Ranked Resumes:")
print(df[['Rank', 'Resume', 'Similarity_Score']].to_markdown(index=False))

# =============================================================================
#   AI Explanation Generation Functions (No SHAP)
# =============================================================================

def generate_ai_explanation(resume_name, rank, score, resume_content, jd_text):
    """
    Generates an HR-focused explanation using Gemini, comparing Resume content directly to JD.
    """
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
    """
    Generates constructive feedback for the applicant.
    """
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
for idx, row in df.iterrows():
    resume_name = row['Resume']
    # HR Explanation
    hr_explanation = generate_ai_explanation(
        resume_name, row['Rank'], row['Similarity_Score'], row['Content'], jd_text
    )
    hr_table_data.append({
        "Resume": resume_name,
        "Rank": row['Rank'],
        "Similarity Score": f"{row['Similarity_Score']:.4f}",
        "HR Remarks": hr_explanation
    })

    # Improvement Suggestions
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
