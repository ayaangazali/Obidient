"""Modern Chat-based UI for Unsiloed Multi-Agent Platform - Diligent Style."""
import streamlit as st
import requests
import json
from typing import Dict, List, Optional
from datetime import datetime
import time

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page config with modern styling
st.set_page_config(
    page_title="Diligent AI - Document Intelligence",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern, clean UI
st.markdown("""
<style>
    /* Main container */
    .main {
        background-color: #f8f9fa;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #1a1d21;
        color: white;
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    /* Chat message styling */
    .chat-message {
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 20%;
    }
    
    .assistant-message {
        background: white;
        border: 1px solid #e5e7eb;
        margin-right: 20%;
    }
    
    .system-message {
        background: #f0f9ff;
        border-left: 4px solid #3b82f6;
        margin: 0 10%;
    }
    
    /* Message header */
    .message-header {
        display: flex;
        align-items: center;
        margin-bottom: 0.5rem;
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    .message-content {
        font-size: 1rem;
        line-height: 1.6;
    }
    
    /* Sources styling */
    .source-card {
        background: #f3f4f6;
        padding: 0.75rem;
        border-radius: 8px;
        margin-top: 0.5rem;
        font-size: 0.85rem;
        border-left: 3px solid #10b981;
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        padding: 1.25rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
    }
    
    /* Risk score badge */
    .risk-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    .risk-low { background: #d1fae5; color: #065f46; }
    .risk-medium { background: #fed7aa; color: #92400e; }
    .risk-high { background: #fecaca; color: #991b1b; }
    .risk-critical { background: #dbeafe; color: #1e3a8a; }
    
    /* Data room styling */
    .dataroom-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
    }
    
    .file-item {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        border: 1px solid #e5e7eb;
        cursor: pointer;
        transition: all 0.2s;
    }
    
    .file-item:hover {
        border-color: #3b82f6;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
    }
    
    /* Input styling */
    .stTextInput input, .stTextArea textarea {
        border-radius: 12px;
        border: 2px solid #e5e7eb;
        padding: 0.75rem;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* Button styling */
    .stButton button {
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        border: none;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        transition: all 0.2s;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# Helper functions
def api_request(method: str, endpoint: str, **kwargs):
    """Make API request with error handling."""
    url = f"{API_BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, **kwargs)
        elif method == "POST":
            response = requests.post(url, **kwargs)
        elif method == "DELETE":
            response = requests.delete(url, **kwargs)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error {response.status_code}: {response.text}")
            return None
    except Exception as e:
        st.error(f"Connection Error: {str(e)}")
        return None


def display_chat_message(role: str, content: str, sources: List[Dict] = None, metadata: Dict = None):
    """Display a chat message in modern style."""
    message_class = f"{role}-message"
    
    # Determine icon
    icon = "🤖" if role == "assistant" else "👤" if role == "user" else "ℹ️"
    
    st.markdown(f"""
    <div class="chat-message {message_class}">
        <div class="message-header">
            {icon} {role.title()}
            {f'<span style="margin-left: auto; font-size: 0.75rem; opacity: 0.7;">{datetime.now().strftime("%H:%M")}</span>' if role != "system" else ""}
        </div>
        <div class="message-content">
            {content}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Display sources if available
    if sources:
        st.markdown("**📚 Sources:**")
        for i, source in enumerate(sources[:3], 1):
            filename = source.get('filename', 'Unknown')
            page = source.get('page', 'N/A')
            score = source.get('score', 0)
            
            st.markdown(f"""
            <div class="source-card">
                <strong>{i}. {filename}</strong> 
                {f"(Page {page})" if page != 'N/A' else ""} 
                <span style="float: right; color: #10b981;">Relevance: {score:.0%}</span>
            </div>
            """, unsafe_allow_html=True)


def display_compliance_analysis(results: Dict):
    """Display compliance analysis in a clean format."""
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"**Summary:** {results.get('summary', 'No summary available')}")
    
    with col2:
        risk_score = results.get('risk_score', 50)
        risk_level = results.get('risk_level', 'medium')
        risk_class = f"risk-{risk_level}"
        
        st.markdown(f"""
        <div style="text-align: center;">
            <div style="font-size: 2.5rem; font-weight: bold; color: #3b82f6;">{risk_score}</div>
            <div style="font-size: 0.9rem; color: #6b7280;">Risk Score</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style="text-align: center; padding-top: 1rem;">
            <span class="risk-badge {risk_class}">{risk_level.upper()}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Clause hits
    if results.get('clause_hits'):
        st.markdown("#### ✅ Compliance Status")
        for hit in results['clause_hits'][:5]:
            status = hit.get('status', 'unknown')
            emoji = "✅" if status == "compliant" else "⚠️" if status == "partial" else "❌"
            st.markdown(f"{emoji} **{hit.get('rule')}**: {status}")
    
    # Recommendations
    if results.get('recommendations'):
        st.markdown("#### 💡 Recommendations")
        for rec in results['recommendations'][:3]:
            st.info(rec)


# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'current_dataroom' not in st.session_state:
    st.session_state.current_dataroom = "General"
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []


# Sidebar - Data Rooms & Settings
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1.5rem 0;">
        <h1 style="margin: 0; font-size: 1.8rem;">💼 Diligent</h1>
        <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; opacity: 0.7;">AI-Powered Document Intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Data Rooms
    st.markdown("### 📁 Data Rooms")
    
    # Get platform stats
    stats = api_request("GET", "/stats")
    if stats:
        total_docs = stats.get('total_documents', 0)
        total_chunks = stats.get('total_chunks', 0)
        
        st.markdown(f"""
        <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <div style="font-size: 1.5rem; font-weight: bold;">{total_docs}</div>
            <div style="font-size: 0.85rem; opacity: 0.8;">Documents</div>
            <div style="font-size: 1.2rem; font-weight: bold; margin-top: 0.5rem;">{total_chunks}</div>
            <div style="font-size: 0.85rem; opacity: 0.8;">Chunks Indexed</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Dataroom selector
    datarooms = ["General", "Compliance", "Financial", "Legal", "M&A"]
    selected_dataroom = st.selectbox(
        "Select Data Room",
        datarooms,
        index=datarooms.index(st.session_state.current_dataroom)
    )
    
    if selected_dataroom != st.session_state.current_dataroom:
        st.session_state.current_dataroom = selected_dataroom
        st.rerun()
    
    st.markdown("---")
    
    # Quick actions
    st.markdown("### ⚡ Quick Actions")
    
    if st.button("📤 Upload Document", use_container_width=True):
        st.session_state.show_upload = True
    
    if st.button("🔍 Search All", use_container_width=True):
        st.session_state.show_search = True
    
    if st.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    
    # Documents list
    st.markdown("### 📄 Recent Documents")
    docs_result = api_request("GET", "/documents")
    if docs_result and docs_result.get('documents'):
        for doc in docs_result['documents'][:5]:
            with st.expander(f"📎 {doc['filename'][:30]}..."):
                st.caption(f"Type: {doc['file_type']}")
                st.caption(f"Chunks: {doc['total_chunks']}")
                st.caption(f"Uploaded: {doc['upload_date'][:10]}")


# Main content area
st.markdown(f"""
<div class="dataroom-header">
    <h1 style="margin: 0; font-size: 2rem;">📁 {st.session_state.current_dataroom} Data Room</h1>
    <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">AI Assistant ready to analyze your documents</p>
</div>
""", unsafe_allow_html=True)

# Display upload modal if triggered
if st.session_state.get('show_upload'):
    with st.expander("📤 Upload Document", expanded=True):
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['pdf', 'docx', 'xlsx', 'txt'],
            help="Upload PDF, DOCX, XLSX, or TXT files"
        )
        
        col1, col2 = st.columns([1, 5])
        with col1:
            if st.button("Upload & Process"):
                if uploaded_file:
                    with st.spinner("Uploading and processing..."):
                        # Upload
                        files = {'file': uploaded_file}
                        upload_result = requests.post(f"{API_BASE_URL}/upload", files=files)
                        
                        if upload_result.status_code == 200:
                            # Ingest
                            ingest_result = api_request(
                                "POST",
                                f"/ingest?filename={uploaded_file.name}"
                            )
                            
                            if ingest_result and ingest_result.get('success'):
                                st.success(f"✅ {uploaded_file.name} processed successfully!")
                                st.session_state.show_upload = False
                                time.sleep(1)
                                st.rerun()
                        else:
                            st.error("Upload failed")
                else:
                    st.warning("Please select a file")
        
        with col2:
            if st.button("Cancel"):
                st.session_state.show_upload = False
                st.rerun()

# Chat messages display
chat_container = st.container()

with chat_container:
    # Display system message if no messages
    if len(st.session_state.messages) == 0:
        display_chat_message(
            "system",
            f"👋 Welcome to the **{st.session_state.current_dataroom}** Data Room! Upload documents and ask me anything about compliance, financials, or general document analysis."
        )
    
    # Display all messages
    for msg in st.session_state.messages:
        display_chat_message(
            msg['role'],
            msg['content'],
            msg.get('sources'),
            msg.get('metadata')
        )

# Chat input at the bottom
st.markdown("<br>" * 2, unsafe_allow_html=True)

# Input area with better styling
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input(
        "Message",
        placeholder="Ask about compliance, financial metrics, or document content...",
        label_visibility="collapsed",
        key="user_input"
    )

with col2:
    send_button = st.button("📤 Send", use_container_width=True)

# Analysis type selector
analysis_col1, analysis_col2 = st.columns(2)

with analysis_col1:
    app_type = st.selectbox(
        "Analysis Mode",
        ["Auto-detect", "Compliance", "Financial"],
        key="app_type"
    )

with analysis_col2:
    if app_type == "Compliance":
        framework = st.selectbox("Framework", ["General", "GDPR", "HIPAA"])
    elif app_type == "Financial":
        analysis_type = st.selectbox(
            "Type",
            ["General", "Ratios", "YoY", "Forecast", "Anomaly"]
        )

# Handle message sending
if send_button and user_input:
    # Add user message
    st.session_state.messages.append({
        'role': 'user',
        'content': user_input
    })
    
    # Prepare request
    payload = {
        "query": user_input,
        "k": 12
    }
    
    if app_type == "Compliance":
        payload["app"] = "compliance"
        payload["framework"] = framework.lower() if framework != "General" else None
    elif app_type == "Financial":
        payload["app"] = "financials"
        payload["analysis_type"] = analysis_type.lower()
    
    # Make API call
    with st.spinner("🤔 Analyzing..."):
        try:
            response = api_request("POST", "/ask", json=payload)
            
            if response:
                # Format response based on type
                if app_type == "Compliance" or (app_type == "Auto-detect" and response.get('agent') == 'ComplianceAuditor'):
                    content = f"### Compliance Analysis\n\n{response.get('summary', 'No summary available')}"
                    
                    # Add structured data
                    if response.get('risk_score'):
                        content += f"\n\n**Risk Score:** {response['risk_score']}/100 ({response.get('risk_level', 'N/A')})"
                    
                    if response.get('recommendations'):
                        content += "\n\n**Recommendations:**\n"
                        for i, rec in enumerate(response['recommendations'][:3], 1):
                            content += f"{i}. {rec}\n"
                    
                elif app_type == "Financial" or (app_type == "Auto-detect" and response.get('agent') == 'FinancialAnalyst'):
                    content = f"### Financial Analysis\n\n{response.get('summary', 'No summary available')}"
                    
                    # Add metrics
                    if response.get('metrics'):
                        content += "\n\n**Key Metrics:**\n"
                        metrics = response['metrics']
                        if isinstance(metrics, dict):
                            for key, value in list(metrics.items())[:5]:
                                content += f"- **{key}**: {value}\n"
                    
                    if response.get('insights'):
                        content += "\n\n**Insights:**\n"
                        for insight in response['insights'][:3]:
                            content += f"- {insight}\n"
                else:
                    content = str(response.get('summary') or response)
                
                # Add assistant message
                st.session_state.messages.append({
                    'role': 'assistant',
                    'content': content,
                    'sources': response.get('sources', []),
                    'metadata': response
                })
        
        except Exception as e:
            st.session_state.messages.append({
                'role': 'assistant',
                'content': f"❌ Sorry, I encountered an error: {str(e)}\n\nPlease make sure documents are uploaded to the data room first.",
                'sources': []
            })
    
    # Rerun to display new messages
    st.rerun()
