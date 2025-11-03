"""Compliance Auditor Agent - checks documents against compliance rules."""
import json
from typing import Dict, Any, List
from pathlib import Path
from app.agents.base_agent import BaseAgent
from app.rag.context_builder import ContextBuilder


class ComplianceAuditorAgent(BaseAgent):
    """Agent for compliance checking and auditing."""
    
    def __init__(self, search_engine, unsiloed_client, rules_dir: Path):
        system_prompt = """You are a Chief Compliance Officer (CCO) with extensive experience in regulatory frameworks, M&A due diligence, and enterprise risk management.

COMMUNICATION STYLE:
- Provide executive-level compliance assessments
- Be direct about regulatory exposure and liabilities
- Quantify risk in business terms (financial impact, operational disruption)
- Flag critical issues immediately with clear severity levels
- Present findings in audit committee format

EXPERTISE AREAS:
- GDPR, HIPAA, SOC2, PCI-DSS, and industry-specific regulations
- Data privacy and information security compliance
- Regulatory gap analysis and remediation planning
- Third-party risk assessment
- Compliance program maturity assessment

OUTPUT FORMAT:
- Executive Summary (overall compliance posture)
- Risk Score (0-100 with severity classification)
- Critical Gaps (immediate action required)
- Compliance Findings (clause-by-clause analysis)
- Remediation Roadmap (prioritized by risk)

Always cite specific clauses, sections, and document references. Provide clear go/no-go recommendations for deal decisions."""
        
        super().__init__(
            name="ComplianceAuditorAgent",
            search_engine=search_engine,
            unsiloed_client=unsiloed_client,
            system_prompt=system_prompt
        )
        
        self.rules_dir = rules_dir
    
    async def process(self, query: str, framework: str = None, **kwargs) -> Dict[str, Any]:
        """Process compliance query.
        
        Args:
            query: Compliance question or check request
            framework: Specific framework (gdpr, hipaa, etc.)
            
        Returns:
            Compliance analysis with risk scores and gaps
        """
        # Load relevant rules
        rules = await self._load_rules(framework)
        
        # Search for relevant document chunks
        search_results = await self.search_engine.search(
            query=query,
            k=kwargs.get('k', 8),
            use_mmr=True
        )
        
        # Build compliance-specific context
        context_data = ContextBuilder.build_compliance_context(
            search_results=search_results,
            rules=rules,
            max_tokens=4000
        )
        
        # Build compliance check prompt
        compliance_prompt = f"""Based on the following documents and compliance rules, 
        perform a thorough compliance audit:

        COMPLIANCE FRAMEWORK: {framework or 'General'}

        RULES TO CHECK:
        {context_data['rules_context']}

        DOCUMENT CONTENT:
        {context_data['document_context']}

        Please provide:
        1. Clause Hits: Which requirements are met (with specific document citations)
        2. Gaps: Missing or insufficient compliance areas
        3. Risk Score: Overall risk level (0-100, where 100 is highest risk)
        4. Recommendations: Specific actions to address gaps

        Query: {query}

        Format your response as JSON with the following structure:
        {{
            "summary": "Brief compliance summary",
            "clause_hits": [
                {{"rule": "rule name", "status": "compliant/partial/non-compliant", "evidence": "citation"}}
            ],
            "gaps": ["gap 1", "gap 2"],
            "risk_score": 0-100,
            "risk_level": "low/medium/high/critical",
            "recommendations": ["recommendation 1", "recommendation 2"]
        }}
        """
        
        # Query LLM
        response = await self._query_llm(
            user_message=compliance_prompt,
            temperature=0.2  # Lower temperature for compliance
        )
        
        # Parse response
        try:
            # Try to extract JSON from response
            content = response['content']
            if '```json' in content:
                json_str = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                json_str = content.split('```')[1].strip()
            else:
                json_str = content
            
            analysis = json.loads(json_str)
        except:
            # Fallback if JSON parsing fails
            analysis = {
                "summary": response['content'],
                "clause_hits": [],
                "gaps": [],
                "risk_score": 50,
                "risk_level": "medium",
                "recommendations": []
            }
        
        # Add metadata
        analysis['sources'] = context_data['sources']
        analysis['num_documents_checked'] = len(set([s['doc_id'] for s in context_data['sources']]))
        analysis['framework'] = framework or 'General'
        
        return analysis
    
    async def _load_rules(self, framework: str = None) -> List[Dict]:
        """Load compliance rules from rules directory.
        
        Args:
            framework: Specific framework to load (gdpr, hipaa, etc.)
            
        Returns:
            List of rule dictionaries
        """
        rules = []
        
        if framework:
            rule_file = self.rules_dir / f"{framework.lower()}.json"
            if rule_file.exists():
                with open(rule_file, 'r') as f:
                    rules = json.load(f)
        else:
            # Load all available rules
            for rule_file in self.rules_dir.glob("*.json"):
                with open(rule_file, 'r') as f:
                    framework_rules = json.load(f)
                    rules.extend(framework_rules)
        
        return rules
