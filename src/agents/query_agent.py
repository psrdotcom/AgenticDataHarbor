"""Query conversion agent using Google ADK."""

import logging
from typing import Any, Dict, Optional

from src.agents.base_agent import BaseAgent, AgentRole


logger = logging.getLogger(__name__)


class QueryAgent(BaseAgent):
    """Agent specialized in converting Oracle SQL to PostgreSQL SQL."""
    
    def __init__(self):
        """Initialize Query Agent."""
        super().__init__(role=AgentRole.QUERY, tools=[])
    
    def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process query conversion task.
        
        Args:
            task: Task dictionary with:
                - query: Oracle SQL query to convert
                - explain: Whether to provide explanation
                
        Returns:
            Conversion result dictionary
        """
        oracle_query = task.get("query", "")
        explain = task.get("explain", True)
        
        logger.info(f"QueryAgent converting Oracle query")
        
        try:
            # Use LLM to convert query
            prompt = f"""
            Convert the following Oracle SQL query to PostgreSQL SQL.
            
            Oracle Query:
            ```sql
            {oracle_query}
            ```
            
            Provide:
            1. The converted PostgreSQL query
            2. {"Explanation of changes made" if explain else ""}
            
            Common conversions to consider:
            - ROWNUM → ROW_NUMBER() OVER() or LIMIT
            - TO_CHAR() → TO_CHAR() (syntax may differ)
            - SYSDATE → CURRENT_TIMESTAMP
            - NVL() → COALESCE()
            - DECODE() → CASE WHEN
            - (+) outer join → LEFT/RIGHT JOIN
            - DUAL table → Remove or use VALUES
            - Sequences: schema.sequence.NEXTVAL → nextval('schema.sequence')
            
            Format your response as:
            PostgreSQL Query:
            ```sql
            <converted query>
            ```
            
            {f"Explanation:\\n<explanation of changes>" if explain else ""}
            """
            
            response = self.call_llm(prompt)
            
            # Extract PostgreSQL query from response
            postgresql_query = self._extract_query(response)
            
            return {
                "status": "success",
                "oracle_query": oracle_query,
                "postgresql_query": postgresql_query,
                "explanation": response if explain else None
            }
            
        except Exception as e:
            logger.error(f"Error in QueryAgent.process_task: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _extract_query(self, response: str) -> str:
        """Extract SQL query from LLM response.
        
        Args:
            response: LLM response text
            
        Returns:
            Extracted SQL query
        """
        # Look for SQL code block
        if "```sql" in response:
            start = response.find("```sql") + 6
            end = response.find("```", start)
            if end > start:
                return response[start:end].strip()
        
        # Fallback: return full response
        return response
