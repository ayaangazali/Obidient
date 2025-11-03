"""Context builder for RAG."""
from typing import List, Dict, Optional


class ContextBuilder:
    """Build context from search results for LLM queries."""
    
    @staticmethod
    def build_context(
        search_results: List[Dict],
        max_tokens: int = 4000,
        include_metadata: bool = True
    ) -> Dict:
        """Build context string from search results.
        
        Args:
            search_results: List of search result dictionaries
            max_tokens: Approximate max tokens for context
            include_metadata: Whether to include source metadata
            
        Returns:
            Dictionary with context string and sources
        """
        context_parts = []
        sources = []
        total_chars = 0
        max_chars = max_tokens * 4  # Rough approximation
        
        for i, result in enumerate(search_results):
            # Build source reference
            source_ref = {
                'chunk_id': result['chunk_id'],
                'doc_id': result['doc_id'],
                'filename': result['document']['filename'],
                'page': result.get('page_number'),
                'section': result.get('section'),
                'score': result.get('score', 0.0)
            }
            
            # Build context chunk
            chunk_text = result['content']
            
            if include_metadata:
                metadata_str = f"[Source: {source_ref['filename']}"
                if source_ref['page']:
                    metadata_str += f", Page {source_ref['page']}"
                if source_ref['section']:
                    metadata_str += f", Section: {source_ref['section']}"
                metadata_str += f"]\n{chunk_text}\n"
                chunk_with_meta = metadata_str
            else:
                chunk_with_meta = f"{chunk_text}\n"
            
            # Check if we're within token limit
            chunk_chars = len(chunk_with_meta)
            if total_chars + chunk_chars > max_chars:
                break
            
            context_parts.append(chunk_with_meta)
            sources.append(source_ref)
            total_chars += chunk_chars
        
        context_string = "\n".join(context_parts)
        
        return {
            'context': context_string,
            'sources': sources,
            'num_chunks': len(sources)
        }
    
    @staticmethod
    def format_sources(sources: List[Dict]) -> str:
        """Format sources as citation string.
        
        Args:
            sources: List of source dictionaries
            
        Returns:
            Formatted citation string
        """
        if not sources:
            return "No sources cited."
        
        citations = []
        for i, source in enumerate(sources, 1):
            citation = f"{i}. {source['filename']}"
            if source.get('page'):
                citation += f" (Page {source['page']})"
            if source.get('section'):
                citation += f" - {source['section']}"
            citations.append(citation)
        
        return "\n".join(citations)
    
    @staticmethod
    def build_compliance_context(
        search_results: List[Dict],
        rules: List[Dict],
        max_tokens: int = 4000
    ) -> Dict:
        """Build context specifically for compliance checking.
        
        Args:
            search_results: Document chunks from search
            rules: Compliance rules to check against
            max_tokens: Max context size
            
        Returns:
            Dictionary with formatted context
        """
        # Build document context
        doc_context = ContextBuilder.build_context(
            search_results,
            max_tokens=max_tokens // 2,
            include_metadata=True
        )
        
        # Build rules context
        rules_parts = []
        for rule in rules:
            rule_text = f"Rule: {rule['name']}\n"
            rule_text += f"Description: {rule['description']}\n"
            if 'requirements' in rule:
                rule_text += f"Requirements: {', '.join(rule['requirements'])}\n"
            rules_parts.append(rule_text)
        
        rules_context = "\n\n".join(rules_parts)
        
        return {
            'document_context': doc_context['context'],
            'rules_context': rules_context,
            'sources': doc_context['sources'],
            'num_chunks': doc_context['num_chunks'],
            'num_rules': len(rules)
        }
    
    @staticmethod
    def build_financial_context(
        search_results: List[Dict],
        extract_tables: bool = True,
        max_tokens: int = 4000
    ) -> Dict:
        """Build context for financial analysis.
        
        Args:
            search_results: Document chunks from search
            extract_tables: Whether to highlight table-like content
            max_tokens: Max context size
            
        Returns:
            Dictionary with formatted context
        """
        # Build base context
        base_context = ContextBuilder.build_context(
            search_results,
            max_tokens=max_tokens,
            include_metadata=True
        )
        
        # Identify potential tables/figures (simple heuristic)
        table_chunks = []
        text_chunks = []
        
        for result in search_results:
            content = result['content']
            # Simple check for table-like content (numbers, columns)
            if extract_tables and ContextBuilder._looks_like_table(content):
                table_chunks.append(result)
            else:
                text_chunks.append(result)
        
        return {
            'context': base_context['context'],
            'sources': base_context['sources'],
            'num_chunks': base_context['num_chunks'],
            'table_chunks': len(table_chunks),
            'text_chunks': len(text_chunks)
        }
    
    @staticmethod
    def _looks_like_table(text: str) -> bool:
        """Simple heuristic to detect table-like content."""
        # Count numbers and special chars
        import re
        numbers = len(re.findall(r'\d+', text))
        lines = text.split('\n')
        
        # If many numbers and multiple lines, likely a table
        return numbers > 5 and len(lines) > 2
