"""Knowledge retrieval agent for searching and extracting relevant information."""

from typing import AsyncGenerator, List, Dict, Any
from google.adk.agents import BaseAgent
from google.adk.events import Event, EventActions
from google.adk.agents.invocation_context import InvocationContext
from google.genai.types import Content, Part
from src.knowledge_base.vector_store import VectorStore
from src.utils.logging_config import logger
from src.config import settings


class RetrievalAgent(BaseAgent):
    """
    Knowledge retrieval agent that searches the knowledge base for relevant information.
    
    This agent is responsible for:
    - Searching the vector store for relevant documents
    - Extracting pertinent information from manuals and past tickets
    - Ranking results by relevance
    - Formatting information for other agents
    """
    
    def __init__(self, name: str = "RetrievalAgent"):
        super().__init__(
            name=name,
            description="Knowledge retrieval agent for searching enterprise knowledge base"
        )
        self._vector_store = VectorStore()
        self._load_knowledge_base()
    
    def _load_knowledge_base(self):
        """Load or build the knowledge base."""
        logger.info("Loading knowledge base...")
        
        if not self._vector_store.load_index():
            logger.info("Knowledge base not found, building from documents...")
            from src.knowledge_base.document_processor import DocumentProcessor
            
            processor = DocumentProcessor()
            processed_data = processor.process_all_documents()
            
            # Combine manuals and tickets for indexing
            all_documents = processed_data["manuals"] + processed_data["tickets"]
            
            if all_documents:
                self._vector_store.build_index(all_documents)
                logger.info("Knowledge base built successfully")
            else:
                logger.warning("No documents found to build knowledge base")
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        """Search knowledge base and return relevant information."""
        logger.info(f"{self.name} starting knowledge retrieval")
        
        # Get search query from session state
        problem_description = ctx.session.state.get("problem_description", "")
        issue_category = ctx.session.state.get("issue_category", "")
        user_message = ctx.session.state.get("user_message", "")
        
        # Construct search query
        search_query = self._construct_search_query(problem_description, issue_category, user_message)
        
        if not search_query:
            yield Event(
                author=self.name,
                content=Content(parts=[Part(text="No search query provided")])
            )
            return
        
        logger.info(f"Searching knowledge base with query: {search_query}")
        
        # Search the knowledge base
        results = self._vector_store.search(search_query, k=5)
        
        if not results:
            response = "I couldn't find specific information in our knowledge base for this issue. This might require escalation to a human agent."
            ctx.session.state["retrieval_status"] = "no_results"
        else:
            # Format results
            response = self._format_search_results(results, search_query)
            ctx.session.state["retrieval_status"] = "success"
            ctx.session.state["retrieved_info"] = response
            
            # Store individual results for other agents
            ctx.session.state["search_results"] = [
                {
                    "document": doc,
                    "relevance_score": score,
                    "type": doc.get("type", "unknown")
                }
                for doc, score in results
            ]
        
        logger.info(f"Retrieved {len(results)} relevant documents")
        
        yield Event(
            author=self.name,
            content=Content(parts=[Part(text=response)])
        )
    
    def _construct_search_query(self, problem_description: str, issue_category: str, user_message: str) -> str:
        """Construct an effective search query from available information."""
        query_parts = []
        
        if problem_description:
            query_parts.append(problem_description)
        elif user_message:
            query_parts.append(user_message)
        
        if issue_category and issue_category.lower() != "general":
            query_parts.append(issue_category)
        
        return " ".join(query_parts).strip()
    
    def _format_search_results(self, results: List[tuple], query: str) -> str:
        """Format search results into a readable response."""
        if not results:
            return "No relevant information found in the knowledge base."
        
        formatted_response = f"Based on your query about '{query}', I found the following relevant information:\n\n"
        
        for i, (doc, score) in enumerate(results, 1):
            if doc.get("type") == "manual":
                formatted_response += f"**{i}. From {doc.get('source', 'Manual')} - {doc.get('title', 'Section')}** (Relevance: {score:.2f})\n"
                content = doc.get('content', '')[:500]  # Limit content length
                if len(doc.get('content', '')) > 500:
                    content += "..."
                formatted_response += f"{content}\n\n"
            
            else:  # ticket
                formatted_response += f"**{i}. Similar Issue Resolution** (Relevance: {score:.2f})\n"
                formatted_response += f"Issue: {doc.get('subject', 'Unknown')}\n"
                formatted_response += f"Resolution: {doc.get('answer', 'No resolution provided')}\n\n"
        
        return formatted_response
    
    def search_specific_category(self, category: str, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Search for information in a specific category."""
        results = self._vector_store.search(f"{category} {query}", k=max_results * 2)
        
        # Filter results by category if possible
        filtered_results = []
        for doc, score in results:
            if category.lower() in doc.get('source', '').lower() or \
               category.lower() in doc.get('title', '').lower() or \
               any(category.lower() in tag.lower() for tag in doc.get('tags', [])):
                filtered_results.append({"document": doc, "score": score})
        
        return filtered_results[:max_results]
