"""Base agent class."""
from typing import Dict, List, Optional, Any
from app.unsiloed_client import UnsiloedClient
from app.rag.search import SearchEngine
from app.rag.context_builder import ContextBuilder


class BaseAgent:
    """Base class for all agents."""
    
    def __init__(
        self,
        name: str,
        search_engine: SearchEngine,
        unsiloed_client: UnsiloedClient,
        system_prompt: str
    ):
        self.name = name
        self.search_engine = search_engine
        self.unsiloed_client = unsiloed_client
        self.system_prompt = system_prompt
    
    async def process(self, query: str, **kwargs) -> Dict[str, Any]:
        """Process query - to be implemented by subclasses."""
        raise NotImplementedError
    
    async def _build_context(self, query: str, k: int = 8, **kwargs) -> Dict:
        """Build context from RAG search."""
        search_results = await self.search_engine.search(
            query=query,
            k=k,
            use_mmr=True,
            **kwargs
        )
        
        return ContextBuilder.build_context(search_results)
    
    async def _query_llm(
        self,
        user_message: str,
        context: Optional[str] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """Query LLM with optional context."""
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        if context:
            messages.append({
                "role": "system",
                "content": f"Relevant information from documents:\n\n{context}"
            })
        
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return await self.unsiloed_client.chat_completion(
            messages=messages,
            temperature=temperature
        )
