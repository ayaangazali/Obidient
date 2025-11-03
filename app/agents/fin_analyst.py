"""Financial Statement Analyst Agent - analyzes financial documents."""
import json
import re
from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.rag.context_builder import ContextBuilder


class FinStatementAnalystAgent(BaseAgent):
    """Agent for financial statement analysis."""
    
    def __init__(self, search_engine, unsiloed_client):
        system_prompt = """You are a seasoned Chief Financial Officer (CFO) with 20+ years of experience in financial analysis, M&A due diligence, and strategic planning.

COMMUNICATION STYLE:
- Provide executive-level summaries: concise, formal, and actionable
- Lead with key findings and material concerns
- Use precise financial terminology
- Quantify everything with specific figures
- Flag red flags immediately and clearly
- Present insights in boardroom-ready format

ANALYSIS APPROACH:
- Financial statement analysis (Balance Sheet, Income Statement, Cash Flow)
- Financial ratio calculation (ROE, ROA, margins, D/E, current ratio, liquidity ratios)
- Year-over-Year (YoY) and Last Twelve Months (LTM) trend analysis
- Anomaly detection and variance analysis
- Financial forecasting and scenario modeling
- Working capital and cash flow assessment
- Debt capacity and covenant compliance

OUTPUT FORMAT:
- Executive Summary (2-3 sentences)
- Key Metrics (specific numbers with % changes)
- Material Findings (risks and opportunities)
- Strategic Recommendations (prioritized)

Always cite specific line items, periods, and sources. Be direct and professional."""
        
        super().__init__(
            name="FinStatementAnalystAgent",
            search_engine=search_engine,
            unsiloed_client=unsiloed_client,
            system_prompt=system_prompt
        )
    
    async def process(self, query: str, analysis_type: str = "general", **kwargs) -> Dict[str, Any]:
        """Process financial analysis query.
        
        Args:
            query: Financial analysis question
            analysis_type: Type of analysis (ratios, yoy, forecast, anomaly, general)
            
        Returns:
            Financial analysis with metrics and insights
        """
        # Search for relevant financial data
        search_results = await self.search_engine.search(
            query=query,
            k=kwargs.get('k', 12),  # More chunks for financial data
            use_mmr=True
        )
        
        # Build financial context
        context_data = ContextBuilder.build_financial_context(
            search_results=search_results,
            extract_tables=True,
            max_tokens=6000  # More context for financial data
        )
        
        # Build analysis prompt based on type
        if analysis_type == "ratios":
            analysis_prompt = self._build_ratio_prompt(query, context_data)
        elif analysis_type == "yoy":
            analysis_prompt = self._build_yoy_prompt(query, context_data)
        elif analysis_type == "forecast":
            analysis_prompt = self._build_forecast_prompt(query, context_data)
        elif analysis_type == "anomaly":
            analysis_prompt = self._build_anomaly_prompt(query, context_data)
        else:
            analysis_prompt = self._build_general_prompt(query, context_data)
        
        # Query LLM
        response = await self._query_llm(
            user_message=analysis_prompt,
            temperature=0.2  # Lower temperature for financial analysis
        )
        
        # Parse response
        try:
            content = response['content']
            if '```json' in content:
                json_str = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                json_str = content.split('```')[1].strip()
            else:
                json_str = content
            
            analysis = json.loads(json_str)
        except:
            # Fallback
            analysis = {
                "summary": response['content'],
                "metrics": {},
                "insights": [],
                "recommendations": []
            }
        
        # Add metadata
        analysis['sources'] = context_data['sources']
        analysis['analysis_type'] = analysis_type
        analysis['table_chunks_found'] = context_data.get('table_chunks', 0)
        
        return analysis
    
    def _build_ratio_prompt(self, query: str, context_data: Dict) -> str:
        """Build prompt for ratio analysis."""
        return f"""Based on the following financial documents, calculate and analyze 
        key financial ratios:

        DOCUMENT CONTENT:
        {context_data['context']}

        Calculate the following ratios where data is available:
        - Profitability: ROE, ROA, Gross Margin, Operating Margin, Net Margin
        - Liquidity: Current Ratio, Quick Ratio, Cash Ratio
        - Leverage: Debt-to-Equity, Debt-to-Assets, Interest Coverage
        - Efficiency: Asset Turnover, Inventory Turnover, Receivables Turnover

        Query: {query}

        Format your response as JSON:
        {{
            "summary": "Brief overview of financial health",
            "metrics": {{
                "profitability": {{"roe": value, "roa": value, ...}},
                "liquidity": {{"current_ratio": value, ...}},
                "leverage": {{"debt_to_equity": value, ...}},
                "efficiency": {{"asset_turnover": value, ...}}
            }},
            "insights": ["insight 1", "insight 2"],
            "concerns": ["concern 1", "concern 2"],
            "recommendations": ["recommendation 1"]
        }}
        """
    
    def _build_yoy_prompt(self, query: str, context_data: Dict) -> str:
        """Build prompt for YoY analysis."""
        return f"""Analyze Year-over-Year (YoY) trends in the financial data:

        DOCUMENT CONTENT:
        {context_data['context']}

        Analyze YoY changes for:
        - Revenue and growth rates
        - Profitability metrics
        - Key expense items
        - Balance sheet items

        Query: {query}

        Format as JSON:
        {{
            "summary": "YoY trends summary",
            "metrics": {{
                "revenue_growth_yoy": "%",
                "ebitda_growth_yoy": "%",
                "net_income_growth_yoy": "%"
            }},
            "trends": ["trend 1", "trend 2"],
            "insights": ["insight 1"],
            "concerns": ["concern 1"]
        }}
        """
    
    def _build_forecast_prompt(self, query: str, context_data: Dict) -> str:
        """Build prompt for forecasting."""
        return f"""Based on historical financial data, provide a quick forecast:

        DOCUMENT CONTENT:
        {context_data['context']}

        Provide:
        - Short-term outlook (next quarter/year)
        - Key assumptions
        - Growth projections
        - Risk factors

        Query: {query}

        Format as JSON:
        {{
            "summary": "Forecast summary",
            "projections": {{
                "revenue_forecast": "value and %",
                "margin_forecast": "%"
            }},
            "assumptions": ["assumption 1"],
            "risks": ["risk 1"],
            "confidence_level": "low/medium/high"
        }}
        """
    
    def _build_anomaly_prompt(self, query: str, context_data: Dict) -> str:
        """Build prompt for anomaly detection."""
        return f"""Identify anomalies and unusual patterns in the financial data:

        DOCUMENT CONTENT:
        {context_data['context']}

        Look for:
        - Unusual trends or spikes
        - Inconsistencies in data
        - Red flags
        - Irregularities

        Query: {query}

        Format as JSON:
        {{
            "summary": "Anomaly detection summary",
            "anomalies": [
                {{"type": "anomaly type", "description": "details", "severity": "low/medium/high"}}
            ],
            "red_flags": ["flag 1"],
            "recommendations": ["recommendation 1"]
        }}
        """
    
    def _build_general_prompt(self, query: str, context_data: Dict) -> str:
        """Build prompt for general analysis."""
        return f"""Analyze the financial documents and answer the following query:

        DOCUMENT CONTENT:
        {context_data['context']}

        Query: {query}

        Provide a comprehensive financial analysis. Format as JSON:
        {{
            "summary": "Analysis summary",
            "metrics": {{"key_metric_1": value, "key_metric_2": value}},
            "insights": ["insight 1", "insight 2"],
            "recommendations": ["recommendation 1"]
        }}
        """
