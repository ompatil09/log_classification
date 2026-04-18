# Log Classification Project - Setup Guide

## Project Status: FULLY FUNCTIONAL ✅

This project implements a hybrid log classification system using Regex, BERT+LogisticRegression, and LLM approaches.

## Quick Start

1. **Activate Virtual Environment:**
   ```bash
   .\venv\Scripts\activate
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements_fixed.txt
   ```

3. **Set Environment Variables:**
   ```bash
   copy .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

4. **Run Server:**
   ```bash
   uvicorn server:app --reload
   ```

5. **Access API:**
   - Main: http://127.0.0.1:8000/
   - Docs: http://127.0.0.1:8000/docs
   - Upload CSV files with columns: `source`, `log_message`

## Fixed Files (Use These Instead of Originals)

- `requirements_fixed.txt` - Contains all necessary dependencies
- `test_fixed.csv` - Properly formatted test data
- `.env.example` - Environment variable template

## Environment Variables Required

```
GROQ_API_KEY=your_groq_api_key_here
```

## Classification Logic

- **LegacyCRM** → LLM (Groq) classification
- **Other sources** → Regex first, then BERT if no match

## Test Data

Upload `test_fixed.csv` through `/docs` interface to test the system.

## Dependencies Installed

- fastapi==0.115.6
- uvicorn==0.32.1
- python-dotenv==1.0.1
- groq==0.9.0
- sentence-transformers==3.3.1
- joblib==1.3.2
- pandas>=2.0.0
- scikit-learn==1.6.0
- streamlit==1.40.2
- python-multipart==0.0.12

## Project Structure

```
project-nlp-log-classification/
├── venv/                    # Virtual environment
├── model/                   # Trained models
├── resources/               # Output files
├── training/                # Training notebooks
├── server.py               # FastAPI server
├── classify.py             # Main classification logic
├── processor_*.py          # Classification processors
├── requirements_fixed.txt  # Fixed dependencies
├── test_fixed.csv         # Fixed test data
├── .env.example           # Environment template
└── PROJECT_SETUP_GUIDE.md # This guide
```
