import streamlit as st
import requests
import os

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Customer Support Intelligence",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Tailwind-like CSS for Dark Mode Aesthetics
st.markdown("""
<style>
    /* Dark Mode Global */
    :root {
        --bg-dark: #0f172a;
        --panel-bg: #1e293b;
        --border-color: #334155;
        --text-main: #f8fafc;
        --text-muted: #94a3b8;
        --accent: #3b82f6;
        --accent-hover: #2563eb;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
    }
    
    .stApp {
        background-color: var(--bg-dark);
        color: var(--text-main);
    }
    
    /* Modern Headers */
    h1, h2, h3 {
        color: var(--text-main) !important;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
    }
    
    .header-container {
        display: flex;
        align-items: center;
        gap: 12px;
        padding-bottom: 20px;
        border-bottom: 1px solid var(--border-color);
        margin-bottom: 24px;
    }
    
    .header-title {
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(90deg, #60a5fa, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Panels/Cards */
    .card {
        background-color: var(--panel-bg);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin-bottom: 16px;
        height: 100%;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .card:hover {
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    
    .card-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--text-main);
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .card-content {
        color: var(--text-muted);
        font-size: 0.95rem;
        line-height: 1.5;
    }

    /* Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-blue { background-color: rgba(59, 130, 246, 0.1); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.2); }
    .badge-red { background-color: rgba(239, 68, 68, 0.1); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.2); }
    .badge-green { background-color: rgba(16, 185, 129, 0.1); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.2); }
    .badge-yellow { background-color: rgba(245, 158, 11, 0.1); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.2); }

    /* Custom Input overrides for Streamlit */
    div[data-baseweb="input"] > div {
        background-color: var(--panel-bg) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="input"] input {
        color: var(--text-main) !important;
    }
    div[data-baseweb="textarea"] > div {
        background-color: var(--panel-bg) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="textarea"] textarea {
        color: var(--text-main) !important;
    }
    
    /* Emotion highlighting */
    .emotion-frustrated { color: #f87171; font-weight: bold; }
    .emotion-confused { color: #fbbf24; font-weight: bold; }
    .emotion-urgent { color: #f43f5e; font-weight: bold; }
    .emotion-neutral { color: #34d399; font-weight: bold; }
    
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="header-container">
    <div style="font-size: 2.5rem;">🧠</div>
    <div>
        <h1 class="header-title">Customer Support Intelligence</h1>
        <div style="color: #94a3b8; font-size: 0.9rem;">AI-Powered Agent Dashboard • Eliminating Context Switching</div>
    </div>
</div>
""", unsafe_allow_html=True)


col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("### 📥 Context Summary")
    st.markdown("<p style='color: #94a3b8; font-size: 0.85rem;'>Simulate a long-winded customer email to extract key insights.</p>", unsafe_allow_html=True)
    
    email_input = st.text_area(
        "Customer Email",
        height=200,
        placeholder="Paste customer email here...",
        value="Hi there, I ordered a package two weeks ago and it still hasn't arrived. The tracking says it was delivered yesterday but I checked everywhere and it's missing! I am extremely frustrated because this was a birthday gift and I need it ASAP. What are you going to do about this??"
    )
    
    if st.button("Extract Context", use_container_width=True):
        with st.spinner("Extracting insights..."):
            try:
                res = requests.post(f"{API_BASE_URL}/api/summarize", json={"text": email_input})
                if res.status_code == 200:
                    summary = res.json().get("summary", {})
                    
                    emotion = summary.get('customer_emotion', 'Neutral')
                    emo_class = "emotion-neutral"
                    if "Frustrated" in emotion or "Angry" in emotion: emo_class = "emotion-frustrated"
                    elif "Confused" in emotion: emo_class = "emotion-confused"
                    elif "Urgent" in emotion: emo_class = "emotion-urgent"

                    st.markdown(f"""
                    <div class="card">
                        <div class="card-title">🔍 Context Analysis</div>
                        <div style="margin-bottom: 12px;">
                            <span style="color: #94a3b8; font-size: 0.85rem;">Key Issue:</span><br/>
                            <span style="color: #f8fafc; font-weight: 500;">{summary.get('key_issue', 'N/A')}</span>
                        </div>
                        <div style="margin-bottom: 12px;">
                            <span style="color: #94a3b8; font-size: 0.85rem;">Customer Emotion:</span><br/>
                            <span class="{emo_class}">{emotion}</span>
                        </div>
                        <div>
                            <span style="color: #94a3b8; font-size: 0.85rem;">Required Action:</span><br/>
                            <span class="badge badge-blue">{summary.get('required_action', 'N/A')}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            except Exception as e:
                st.error("Backend not running or error connecting.")

with col2:
    st.markdown("### ⚡ Live Inquiry & Policy Resolution")
    st.markdown("<p style='color: #94a3b8; font-size: 0.85rem;'>Type a complaint or issue below. Semantic search will instantly surface relevant policies.</p>", unsafe_allow_html=True)
    
    # Live Search Input
    query = st.text_input("Live Inquiry", placeholder="Start typing customer issue here (e.g., 'missing package', 'app sync failed')...")
    
    if query:
        try:
            res = requests.post(f"{API_BASE_URL}/api/search", json={"query": query})
            if res.status_code == 200:
                data = res.json()
                policy = data.get("policy")
                suggested_response = data.get("suggested_response")
                
                col_a, col_b = st.columns(2)
                
                with col_a:
                    if policy:
                        st.markdown(f"""
                        <div class="card">
                            <div class="card-title">
                                📚 Relevant Policy
                                <span class="badge badge-yellow" style="margin-left: auto;">{policy.get('category')}</span>
                            </div>
                            <h4 style="color: #e2e8f0; margin-bottom: 8px; font-size: 1rem;">{policy.get('title')}</h4>
                            <div class="card-content">{policy.get('content')}</div>
                            <div style="margin-top: 16px; font-size: 0.8rem; color: #64748b;">Policy ID: {policy.get('id')}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="card" style="display: flex; align-items: center; justify-content: center; min-height: 200px;">
                            <div style="color: #64748b; text-align: center;">
                                <i>No matching policy found.</i><br/>Try typing more keywords.
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                with col_b:
                    st.markdown(f"""
                    <div class="card" style="border-color: rgba(16, 185, 129, 0.3);">
                        <div class="card-title">
                            💬 Suggested Empathic Response
                            <span class="badge badge-green" style="margin-left: auto;">AI Gen</span>
                        </div>
                        <div class="card-content" style="color: #f8fafc; font-size: 1rem; font-style: italic;">
                            "{suggested_response}"
                        </div>
                        <button style="margin-top: 16px; width: 100%; background-color: var(--accent); color: white; border: none; padding: 8px; border-radius: 6px; cursor: pointer; font-weight: 500;">
                            Copy to Clipboard
                        </button>
                    </div>
                    """, unsafe_allow_html=True)
                    
        except Exception as e:
            st.error("Error communicating with backend API.")
    else:
        st.markdown("""
        <div style="height: 300px; display: flex; align-items: center; justify-content: center; border: 1px dashed var(--border-color); border-radius: 12px; margin-top: 20px;">
            <div style="color: #64748b; text-align: center;">
                <span style="font-size: 2rem;">⌨️</span><br/>
                Start typing in the Live Inquiry box to instantly retrieve policies and generate responses.
            </div>
        </div>
        """, unsafe_allow_html=True)
