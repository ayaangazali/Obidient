"""Orchestrator Agent - routes queries to appropriate agents."""
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.compliance_auditor import ComplianceAuditorAgent
from app.agents.fin_analyst import FinStatementAnalystAgent


class OrchestratorAgent(BaseAgent):
    """Agent that orchestrates and routes queries to specialized agents."""
    
    def __init__(
        self,
        search_engine,
        unsiloed_client,
        compliance_agent: ComplianceAuditorAgent,
        financial_agent: FinStatementAnalystAgent
    ):
        system_prompt = """You are an Executive Due Diligence Coordinator with expertise in M&A analysis. 
        You route queries to specialized teams (Compliance or Financial Analysis) based on the nature of the inquiry.
        
        You understand executive priorities and ensure queries reach the right subject matter experts.
        Route compliance/regulatory/risk queries to the CCO team.
        Route financial/valuation/performance queries to the CFO team."""
        
        super().__init__(
            name="OrchestratorAgent",
            search_engine=search_engine,
            unsiloed_client=unsiloed_client,
            system_prompt=system_prompt
        )
        
        self.compliance_agent = compliance_agent
        self.financial_agent = financial_agent
    
    async def process(self, query: str, app_type: str = None, **kwargs) -> Dict[str, Any]:
        """Route and process query.
        
        Args:
            query: User query
            app_type: Explicit app type ("compliance" or "financials")
            
        Returns:
            Response from the appropriate agent
        """
        # If app type is explicit, route directly
        if app_type == "compliance":
            result = await self.compliance_agent.process(query, **kwargs)
            result['agent'] = 'ComplianceAuditor'
            return result
        elif app_type == "financials":
            result = await self.financial_agent.process(query, **kwargs)
            result['agent'] = 'FinancialAnalyst'
            return result
        
        # Otherwise, intelligently route based on query content
        detected_type = await self._detect_query_type(query)
        
        if detected_type == "compliance":
            result = await self.compliance_agent.process(query, **kwargs)
            result['agent'] = 'ComplianceAuditor'
            result['auto_routed'] = True
        else:
            result = await self.financial_agent.process(query, **kwargs)
            result['agent'] = 'FinancialAnalyst'
            result['auto_routed'] = True
        
        return result
    
    async def _detect_query_type(self, query: str) -> str:
        """Detect whether query is compliance or financial.
        
        Args:
            query: User query
            
        Returns:
            "compliance" or "financials"
        """
        # Simple keyword-based detection
        compliance_keywords = [
            'gdpr', 'hipaa', 'compliance', 'regulation', 'privacy',
            'data protection', 'audit', 'regulatory', 'policy',
            'security', 'risk', 'standard', 'framework', 'requirement'
        ]
        
        financial_keywords = [
            'revenue', 'profit', 'margin', 'ratio', 'financial',
            'balance sheet', 'income statement', 'cash flow',
            'roe', 'roa', 'debt', 'equity', 'assets', 'liabilities',
            'forecast', 'trend', 'yoy', 'growth', 'earnings'
        ]
        
        query_lower = query.lower()
        
        compliance_score = sum(1 for kw in compliance_keywords if kw in query_lower)
        financial_score = sum(1 for kw in financial_keywords if kw in query_lower)
        
        if compliance_score > financial_score:
            return "compliance"
        else:
            return "financials"
