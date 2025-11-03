"""Streamlit frontend for Unsiloed Multi-Agent Platform."""
import streamlit as st
import requests
import json
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List
import pandas as pd


# Configuration
API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Unsiloed Multi-Agent Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


def api_request(method: str, endpoint: str, **kwargs):
    """Make API request."""
    url = f"{API_BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, **kwargs)
        elif method == "POST":
            response = requests.post(url, **kwargs)
        elif method == "DELETE":
            response = requests.delete(url, **kwargs)
        
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None


def display_sources(sources: List[Dict]):
    """Display source citations."""
    if not sources:
        return
    
    st.markdown("### 📚 Sources")
    for i, source in enumerate(sources, 1):
        citation = f"**{i}.** {source['filename']}"
        if source.get('page'):
            citation += f" (Page {source['page']})"
        if source.get('section'):
            citation += f" - {source['section']}"
        if source.get('score'):
            citation += f" - Relevance: {source['score']:.2%}"
        st.markdown(citation)


def display_compliance_results(results: Dict):
    """Display compliance analysis results."""
    st.markdown("### 📋 Compliance Analysis")
    
    # Summary
    st.markdown(f"**Summary:** {results.get('summary', 'No summary available')}")
    
    # Risk Score with gauge
    risk_score = results.get('risk_score', 50)
    risk_level = results.get('risk_level', 'medium')
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Risk gauge
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=risk_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Risk Score"},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkred" if risk_score > 70 else "orange" if risk_score > 40 else "green"},
                'steps': [
                    {'range': [0, 33], 'color': "lightgreen"},
                    {'range': [33, 66], 'color': "lightyellow"},
                    {'range': [66, 100], 'color': "lightcoral"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 80
                }
            }
        ))
        fig.update_layout(height=250)
        st.plotly_chart(fig, use_container_width=True)
        
        st.metric("Risk Level", risk_level.upper())
    
    with col2:
        # Clause Hits
        if results.get('clause_hits'):
            st.markdown("#### ✅ Compliance Status")
            for hit in results['clause_hits']:
                status = hit.get('status', 'unknown')
                emoji = "✅" if status == "compliant" else "⚠️" if status == "partial" else "❌"
                st.markdown(f"{emoji} **{hit.get('rule')}**: {status}")
                if hit.get('evidence'):
                    st.caption(f"Evidence: {hit['evidence'][:100]}...")
    
    # Gaps
    if results.get('gaps'):
        st.markdown("#### ⚠️ Compliance Gaps")
        for gap in results['gaps']:
            st.warning(gap)
    
    # Recommendations
    if results.get('recommendations'):
        st.markdown("#### 💡 Recommendations")
        for rec in results['recommendations']:
            st.info(rec)
    
    # Display sources
    if results.get('sources'):
        display_sources(results['sources'])


def display_financial_results(results: Dict):
    """Display financial analysis results."""
    st.markdown("### 💰 Financial Analysis")
    
    # Summary
    st.markdown(f"**Summary:** {results.get('summary', 'No summary available')}")
    
    # Metrics
    if results.get('metrics'):
        metrics = results['metrics']
        
        # Display metrics in organized sections
        if isinstance(metrics, dict):
            # Categorized metrics
            tabs = st.tabs(["Overview", "Profitability", "Liquidity", "Leverage", "Efficiency"])
            
            with tabs[0]:
                # Overall metrics
                if 'revenue_growth_yoy' in metrics or 'net_income_growth_yoy' in metrics:
                    cols = st.columns(3)
                    if 'revenue_growth_yoy' in metrics:
                        cols[0].metric("Revenue Growth YoY", metrics['revenue_growth_yoy'])
                    if 'net_income_growth_yoy' in metrics:
                        cols[1].metric("Net Income Growth YoY", metrics['net_income_growth_yoy'])
            
            with tabs[1]:
                # Profitability metrics
                if 'profitability' in metrics:
                    prof = metrics['profitability']
                    cols = st.columns(3)
                    for i, (key, value) in enumerate(prof.items()):
                        cols[i % 3].metric(key.upper(), f"{value}%" if isinstance(value, (int, float)) else value)
            
            with tabs[2]:
                # Liquidity metrics
                if 'liquidity' in metrics:
                    liq = metrics['liquidity']
                    cols = st.columns(3)
                    for i, (key, value) in enumerate(liq.items()):
                        cols[i % 3].metric(key.replace('_', ' ').title(), f"{value:.2f}" if isinstance(value, (int, float)) else value)
            
            with tabs[3]:
                # Leverage metrics
                if 'leverage' in metrics:
                    lev = metrics['leverage']
                    cols = st.columns(3)
                    for i, (key, value) in enumerate(lev.items()):
                        cols[i % 3].metric(key.replace('_', ' ').title(), f"{value:.2f}" if isinstance(value, (int, float)) else value)
            
            with tabs[4]:
                # Efficiency metrics
                if 'efficiency' in metrics:
                    eff = metrics['efficiency']
                    cols = st.columns(3)
                    for i, (key, value) in enumerate(eff.items()):
                        cols[i % 3].metric(key.replace('_', ' ').title(), f"{value:.2f}" if isinstance(value, (int, float)) else value)
    
    # Insights
    if results.get('insights'):
        st.markdown("#### 💡 Key Insights")
        for insight in results['insights']:
            st.info(insight)
    
    # Concerns
    if results.get('concerns'):
        st.markdown("#### ⚠️ Concerns")
        for concern in results['concerns']:
            st.warning(concern)
    
    # Recommendations
    if results.get('recommendations'):
        st.markdown("#### 📈 Recommendations")
        for rec in results['recommendations']:
            st.success(rec)
    
    # Display sources
    if results.get('sources'):
        display_sources(results['sources'])


# Main App
def main():
    st.title("📊 Unsiloed Multi-Agent Document Platform")
    st.markdown("*AI-powered compliance and financial document analysis*")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Settings")
        
        # Get platform stats
        stats = api_request("GET", "/stats")
        if stats:
            st.metric("Documents", stats.get('total_documents', 0))
            st.metric("Chunks Indexed", stats.get('total_chunks', 0))
            st.caption(f"Model: {stats.get('embedding_model', 'N/A')}")
        
        st.divider()
        
        # Document management
        st.header("📁 Documents")
        docs = api_request("GET", "/documents")
        if docs and docs.get('documents'):
            for doc in docs['documents'][:5]:
                st.caption(f"• {doc['filename']} ({doc['total_chunks']} chunks)")
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📂 Data Room", "⚖️ Compliance", "💼 Financials"])
    
    # Tab 1: Data Room
    with tab1:
        st.header("Data Room")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📤 Upload Document")
            uploaded_file = st.file_uploader(
                "Choose a file",
                type=['pdf', 'docx', 'xlsx', 'txt']
            )
            
            if uploaded_file and st.button("Upload & Ingest"):
                with st.spinner("Uploading and ingesting document..."):
                    # Upload
                    files = {'file': uploaded_file}
                    upload_result = requests.post(f"{API_BASE_URL}/upload", files=files)
                    
                    if upload_result.status_code == 200:
                        st.success("✅ File uploaded!")
                        
                        # Ingest
                        ingest_result = api_request(
                            "POST",
                            f"/ingest?filename={uploaded_file.name}"
                        )
                        
                        if ingest_result and ingest_result.get('success'):
                            st.success(f"✅ Document ingested: {ingest_result['total_chunks']} chunks created")
                            st.json(ingest_result)
                        else:
                            st.error("Failed to ingest document")
        
        with col2:
            st.subheader("🔍 Search Documents")
            search_query = st.text_input("Search query")
            search_k = st.slider("Number of results", 1, 20, 8)
            
            if st.button("Search") and search_query:
                with st.spinner("Searching..."):
                    results = api_request(
                        "GET",
                        f"/search?query={search_query}&k={search_k}"
                    )
                    
                    if results and results.get('results'):
                        st.markdown(f"**Found {results['count']} results**")
                        for i, result in enumerate(results['results'], 1):
                            with st.expander(f"{i}. {result['document']['filename']} - Score: {result.get('score', 0):.2%}"):
                                st.markdown(result['content'])
                                st.caption(f"Doc ID: {result['doc_id']} | Chunk: {result.get('chunk_index')}")
        
        # List all documents
        st.subheader("📚 All Documents")
        if docs and docs.get('documents'):
            doc_df = pd.DataFrame(docs['documents'])
            st.dataframe(doc_df[['filename', 'file_type', 'total_pages', 'total_chunks', 'upload_date']])
    
    # Tab 2: Compliance
    with tab2:
        st.header("⚖️ Compliance Auditor")
        
        compliance_query = st.text_area(
            "Enter compliance question or audit request",
            placeholder="Check if our privacy policy is GDPR compliant..."
        )
        
        col1, col2 = st.columns(2)
        with col1:
            framework = st.selectbox(
                "Framework",
                ["General", "GDPR", "HIPAA"],
                index=0
            )
        with col2:
            k_compliance = st.slider("Context chunks", 1, 20, 8, key="compliance_k")
        
        if st.button("🔍 Analyze Compliance", type="primary"):
            if not compliance_query:
                st.warning("Please enter a compliance question")
            else:
                with st.spinner("Analyzing compliance..."):
                    payload = {
                        "query": compliance_query,
                        "app": "compliance",
                        "framework": framework.lower() if framework != "General" else None,
                        "k": k_compliance
                    }
                    
                    results = api_request("POST", "/ask", json=payload)
                    
                    if results:
                        display_compliance_results(results)
    
    # Tab 3: Financials
    with tab3:
        st.header("💼 Financial Statement Analyst")
        
        financial_query = st.text_area(
            "Enter financial analysis question",
            placeholder="Calculate profitability ratios for the latest quarter..."
        )
        
        col1, col2 = st.columns(2)
        with col1:
            analysis_type = st.selectbox(
                "Analysis Type",
                ["General", "Ratios", "YoY", "Forecast", "Anomaly"],
                index=0
            )
        with col2:
            k_financial = st.slider("Context chunks", 1, 20, 12, key="financial_k")
        
        if st.button("📊 Analyze Financials", type="primary"):
            if not financial_query:
                st.warning("Please enter a financial question")
            else:
                with st.spinner("Analyzing financials..."):
                    payload = {
                        "query": financial_query,
                        "app": "financials",
                        "analysis_type": analysis_type.lower(),
                        "k": k_financial
                    }
                    
                    results = api_request("POST", "/ask", json=payload)
                    
                    if results:
                        display_financial_results(results)


if __name__ == "__main__":
    main()
