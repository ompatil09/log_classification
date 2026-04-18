import streamlit as st
import joblib
import os
import requests
import pandas as pd
import time
import io
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="LogAI Sentinel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    /* Main Background & Fonts */
    .stApp {
        background: radial-gradient(circle at top right, #1E1E2E, #181825);
        color: #CDD6F4;
        font-family: 'Inter', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #cba6f7 !important;
        font-weight: 700;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #11111B;
        border-right: 1px solid #313244;
    }
    
    /* Buttons */
    div.stButton > button {
        background: linear-gradient(135deg, #89b4fa 0%, #b4befe 100%);
        color: #1e1e2e;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(137, 180, 250, 0.4);
    }
    
    /* Cards (Using st.markdown containers) */
    .metric-card {
        background-color: #1e1e2e;
        border: 1px solid #313244;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input, .stTextArea > div > div > textarea {
        background-color: #181825;
        color: #CDD6F4;
        border: 1px solid #313244;
        border-radius: 6px;
    }
    
    /* Dataframe */
    [data-testid="stDataFrame"] {
        border: 1px solid #313244;
        border-radius: 8px;
        background-color: #1e1e2e;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://img.icons8.com/3d-fluency/94/artificial-intelligence.png", width=64)
    st.title("LogAI Sentinel")
    st.markdown("### Intelligent Log Analysis")
    st.markdown("---")
    
    page = st.radio("Navigation", 
                    ["🔍  Log Inspector", "📂  Batch Processor", "📡  Live Monitor"],
                    index=0)
    
    st.markdown("---")
    st.markdown("### System Status")
    st.caption("Backend: **FastAPI** ⚡")
    st.caption("Models: **Regex + BERT + LLM** 🧠")

# --- GLOBAL CONFIG ---
MODEL_PATH = "model/log_classifier.joblib"
VECTORIZER_PATH = "model/log_vectorizer.joblib"
SERVER_URL = "http://127.0.0.1:8000"

# --- PAGE 1: LOG INSPECTOR (Single) ---
if "Inspector" in page:
    col1, col2 = st.columns([2, 1])
    with col1:
        st.header("🔍 Single Log Inspector")
        st.markdown("Analyze individual log entries with our hybrid classification engine.")
        
        log_input = st.text_area("Log Entry", height=150, placeholder="Paste your log message here...")
        
        if st.button("Analyze Log", use_container_width=True):
            if log_input.strip():
                # Try to use the backend for consistency since we have it
                try:
                    # Creating a "real-time" ingest for single log to use the pipeline logic
                    payload = {"log_message": log_input, "source": "UI-Inspector"}
                    response = requests.post(f"{SERVER_URL}/logs/realtime/ingest", json=payload)
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.markdown("### Analysis Result")
                        res_col1, res_col2, res_col3 = st.columns(3)
                        
                        # Dynamic color based on confidence
                        conf = result.get('confidence_score', 0)
                        conf_color = "#a6e3a1" if conf > 0.8 else "#f9e2af" if conf > 0.5 else "#f38ba8"
                        
                        with res_col1:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div style="font-size: 0.8rem; color: #a6adc8;">Category</div>
                                <div style="font-size: 1.2rem; font-weight: bold; color: #89b4fa;">{result.get('log_category')}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        with res_col2:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div style="font-size: 0.8rem; color: #a6adc8;">Method</div>
                                <div style="font-size: 1.2rem; font-weight: bold; color: #cba6f7;">{result.get('classification_method')}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        with res_col3:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div style="font-size: 0.8rem; color: #a6adc8;">Confidence</div>
                                <div style="font-size: 1.2rem; font-weight: bold; color: {conf_color};">{conf:.2%}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                    else:
                        st.error(f"Backend Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection Failed: {e}. Is the backend running?")
            else:
                st.warning("Please enter a log message.")
    
    with col2:
        st.markdown("### How it works")
        st.info("""
        **1. BERT Model**: Checks for semantic similarities.
        
        **2. Regex Patterns**: Matches known static formats.
        
        **3. LLM (AI)**: Deciphers complex or unknown errors.
        """)

# --- PAGE 2: BATCH PROCESSOR ---
elif "Batch" in page:
    st.header("📂 Batch Log Processor")
    st.markdown("Upload large datasets for bulk classification using the backend pipeline.")
    
    upload_container = st.container()
    with upload_container:
        uploaded_file = st.file_uploader("Drop CSV or Excel file", type=["csv", "xlsx"])
        
    if uploaded_file:
        if st.button("🚀 Process Batch", use_container_width=True):
            progress_bar = st.progress(0, text="Uploading...")
            try:
                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                response = requests.post(f"{SERVER_URL}/logs/upload", files=files)
                
                if response.status_code == 200:
                    progress_bar.progress(50, text="Classifying logs on server...")
                    data = response.json()
                    job_id = data["jobId"]
                    
                    # Simulating processing time if needed, or just fetch immediately
                    time.sleep(1) 
                    
                    # Fetch result
                    download_res = requests.get(f"{SERVER_URL}/logs/download/{job_id}")
                    if download_res.status_code == 200:
                        progress_bar.progress(100, text="Complete!")
                        st.success(f"✅ Successfully processed {data['processed_count']} logs.")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.download_button(
                                label="📥 Download Classified File",
                                data=download_res.content,
                                file_name=f"classified_{uploaded_file.name}.csv",
                                mime="text/csv",
                                use_container_width=True
                            )
                        with col2:
                            # Preview
                            df_preview = pd.read_csv(io.BytesIO(download_res.content))
                            st.metric("Total Rows", len(df_preview))
                            
                        st.markdown("### Data Preview")
                        st.dataframe(df_preview.head(10), use_container_width=True)
                        
                        # Quick Stat
                        if "log_category" in df_preview.columns:
                            fig = px.pie(df_preview, names='log_category', title='Category Distribution', hole=0.4)
                            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
                            st.plotly_chart(fig, use_container_width=True)
                            
                    else:
                        st.error("Failed to download results.")
                else:
                    st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")

# --- PAGE 3: LIVE MONITOR ---
elif "Live" in page:
    st.header("📡 Live Log Monitor")
    st.markdown("Real-time stream of incoming logs via WebSocket/API.")
    
    with st.expander("⚙️ Connection Configuration", expanded=True):
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            endpoint = st.text_input("Endpoint", SERVER_URL, disabled=True)
        with c2:
            api_key = st.text_input("API Key (Simulated)", type="password", placeholder="Enter any key...")
        with c3:
            st.write("") # Spacer
            st.write("") 
            connect = st.toggle("🔴 Connect", value=False)
            
    if connect:
        st.toast("Listening for logs...", icon="📡")
        
        # Layout: Left for feed, Right for analytics
        feed_col, stat_col = st.columns([7, 3])
        
        with feed_col:
            st.markdown("### 📜 Log Feed")
            log_placeholder = st.empty()
            
        with stat_col:
            st.markdown("### 📊 Live Stats")
            chart_placeholder = st.empty()
            
        # Polling Step
        try:
            response = requests.get(f"{SERVER_URL}/logs/realtime/peek?limit=50")
            if response.status_code == 200:
                logs = response.json()
                if logs:
                    df = pd.DataFrame(logs)
                    
                    # Display Feed
                    with log_placeholder.container():
                        # Styled display for latest 5 logs
                        for _, row in df.tail(5)[::-1].iterrows(): # Show newest top
                            level = row.get('level', 'INFO')
                            log_cat = row.get('log_category', '')
                            
                            if level == "ANOMALY":
                                color = "#cba6f7" # Purple
                                icon = "🚨"
                            elif level == "ERROR":
                                color = "#f38ba8" # Red
                                icon = "❌"
                            elif level == "WARNING":
                                color = "#fab387" # Peach
                                icon = "⚠️"
                            else:
                                color = "#a6e3a1" # Green
                                icon = "ℹ️"
                                
                            st.markdown(f"""
                            <div style="background: rgba(30, 30, 46, 0.8); border-left: 4px solid {color}; padding: 10px; margin-bottom: 8px; border-radius: 4px;">
                                <div style="font-size: 0.75rem; color: #a6adc8;">{row.get('timestamp', 'Now')} | {row.get('source', 'Unknown')}</div>
                                <div style="font-weight: 500;">{row.get('log_message')}</div>
                                <div style="font-size: 0.8rem; font-weight: bold; color: {color};">{icon} {level} <span style="font-weight: normal; color: #6c7086;">({log_cat})</span></div>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    # Update Stats
                    if not df.empty and "log_category" in df.columns:
                        cat_counts = df['log_category'].value_counts()
                        fig = px.bar(
                            x=cat_counts.values, 
                            y=cat_counts.index, 
                            orientation='h', 
                            title="Recent Events",
                            labels={'x': 'Count', 'y': 'Category'},
                            color=cat_counts.index
                        )
                        fig.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)", 
                            plot_bgcolor="rgba(0,0,0,0)", 
                            font=dict(color="#CDD6F4"),
                            height=300,
                            margin=dict(l=0, r=0, t=30, b=0),
                            showlegend=False
                        )
                        chart_placeholder.plotly_chart(fig, use_container_width=True)
                        
            else:
                st.error(f"Backend Error: {response.status_code}")
                
        except Exception as e:
            st.error(f"Stream Disconnected: Is the Backend Running on port 8000? {e}")
        
        time.sleep(2) # Polling interval
        st.rerun()
