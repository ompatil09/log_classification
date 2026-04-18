import sys
import os

# Ensure parent directory is in python path to import processors
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from processor_bert import model_embedding, model_classification
from processor_regex import classify_with_regex
from processor_llm import classify_with_llm
import numpy as np

# Configuration
BERT_CONFIDENCE_THRESHOLD = 0.85 

def classify_log_pipeline(log_message):
    """
    3-Stage Classification Pipeline:
    1. BERT (High Confidence)
    2. Regex (Fallback)
    3. LLM (Final Resort)
    """
    
    # --- STAGE 1: BERT ---
    try:
        embeddings = model_embedding.encode([log_message])
        probs = model_classification.predict_proba(embeddings)[0]
        confidence = max(probs)
        prediction = model_classification.predict(embeddings)[0]

        if confidence >= BERT_CONFIDENCE_THRESHOLD:
            return {
                "target_label": prediction,
                "classification_method": "BERT",
                "confidence_score": float(confidence)
            }
    except Exception as e:
        print(f"[Pipeline] BERT Stage Error: {e}")

    # --- STAGE 2: Regex ---
    try:
        label = classify_with_regex(log_message)
        if label:
            return {
                "target_label": label,
                "classification_method": "Regex",
                "confidence_score": 1.0
            }
    except Exception as e:
        print(f"[Pipeline] Regex Stage Error: {e}")

    # --- STAGE 3: LLM ---
    try:
        # LLM usually handles unstructured data. 
        # classify_with_llm returns a string category.
        label = classify_with_llm(log_message)
        
        # Determine confidence for LLM (heuristic/placeholder as logprobs might not be avail)
        # If it returns "Unclassified", confidence is low.
        llm_conf = 0.9 if label != "Unclassified" else 0.0

        return {
            "target_label": label,
            "classification_method": "LLM",
            "confidence_score": llm_conf
        }
    except Exception as e:
        print(f"[Pipeline] LLM Stage Error: {e}")
        return {
            "target_label": "Error",
            "classification_method": "Failure",
            "confidence_score": 0.0
        }
