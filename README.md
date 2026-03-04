# 📄 CV Analyzer Suite (Streamlit) — Classifier • Ranker • Parser

A Streamlit application to **analyze PDF resumes** with three modules:
- **CV Classifier** (predicts job category with probabilities)
- **CV Ranker** (matches multiple CVs to a Job Description)
- **Resume Parser** (extracts structured info + export)

---

## ✨ Features

### 1) CV Classifier
- Upload a **PDF CV**
- Extract text using **Apache Tika**
- NLP preprocessing (lowercasing, cleaning, tokenization, lemmatization, stopwords removal)
- **TF-IDF** vectorization
- Predicts **Top-N job categories** with probabilities

### 2) CV Ranker (CV ↔ Job Description)
- Upload a **Job Description (PDF)** and **multiple CVs (PDF)**
- Extract skills using a predefined skills list (`Data/final_skills.txt`)
- Compute semantic similarity using **SentenceTransformer** + cosine similarity
- Displays a ranked list of the best matching CVs
- Optional: send emails to selected candidates *(see Security section)*

### 3) PDF Resume Parser
Extracts and displays:
- Name (spaCy NER + fallback to filename)
- Email(s)
- GitHub / LinkedIn links
- Phone number(s)
- Sections like: education, experience, projects, skills, etc.
- Extracts first-page image from the PDF (if present)
- Export results as **CSV**

---

## 🖼️ Screenshots

### Parsing
![Parsing](screenshots/Parsing.png)

### Extract CV Metadata
![Extract CV Metadata](screenshots/extract_cv_metadata.png)

### Extract CV Metadata (2)
![Extract CV Metadata Second](screenshots/extract_cv_metadata_second.png)

### CV Classifier
![CV Classifier](screenshots/CV_classifier.png)

### Similarity with Job Description
![Similarity with Job Description](screenshots/similarity_with_jobDescription.png)

### Models Evaluations
![Models Evaluations](screenshots/Models_Evaluations.png)

### RandomForest Evaluation Details
![RandomForest Evaluation Details](screenshots/RandomForest_Evaluation_Details.png)




