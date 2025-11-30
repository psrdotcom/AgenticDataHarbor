"""Agent router for intelligent task orchestration."""

import logging
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent, AgentRole
from src.agents.schema_agent import SchemaAgent
from src.agents.data_agent import DataAgent
from src.agents.validation_agent import ValidationAgent
from src.agents.query_agent import QueryAgent
from src.migration.db_connector import DatabaseConnector


logger = logging.getLogger(__name__)


class AgentRouter(BaseAgent):
    """Router agent that orchestrates tasks across specialized agents."""
    
    def __init__(self, db_connector: Optional[DatabaseConnector] = None):
        """Initialize Agent Router.
        
        Args:
            db_connector: Database connector instance
        """
        super().__init__(role=AgentRole.ROUTER, tools=[])
        
        # Initialize specialized agents
        self.schema_agent = SchemaAgent(db_connector)
        self.data_agent = DataAgent(db_connector)
        self.validation_agent = ValidationAgent(db_connector)
        self.query_agent = QueryAgent()
        
        self.agents = {
            "schema": self.schema_agent,
            "data": self.data_agent,
            "validation": self.validation_agent,
            "query": self.query_agent
        }
        
        logger.info("AgentRouter initialized with 4 specialized agents")
    
    def route_task(self, task_description: str) -> str:
        """Route a task to the appropriate agent using LLM.
        
        Args:
            task_description: Natural language task description
            
        Returns:
            Agent name to route to
        """
        prompt = f"""
        You are a task router for a database migration system. Analyze the following task and determine which specialized agent should handle it.
        
        Available agents:
        - schema: Handles schema migration, DDL conversion, table structure analysis
        - data: Handles data migration, batch transfers, row counting
        - validation: Handles validation, quality checks, data comparison
        - query: Handles SQL query conversion from Oracle to PostgreSQL
        
        Task: {task_description}
        
        Respond with ONLY the agent name (schema, data, validation, or query).
        """
        
        response = self.call_llm(prompt).strip().lower()
        
        # Validate response
        if response in self.agents:
            return response
        
        # Default to schema if unclear
        logger.warning(f"Could not determine agent from response: {response}, defaulting to schema")
        return "schema"
    
    def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process a task by routing to appropriate agent.
        
        Args:
            task: Task dictionary with:
                - description: Task description (for LLM routing)
                - agent: Optional specific agent to use
                - action: Action to perform
                - ... other task-specific parameters
                
        Returns:
            Result dictionary
        """
        # Determine which agent to use
        if "agent" in task:
            agent_name = task["agent"]
        else:
            task_description = task.get("description", "")
            agent_name = self.route_task(task_description)
        
        logger.info(f"Routing task to {agent_name} agent")
        
        # Get the agent
        agent = self.agents.get(agent_name)
        if not agent:
            return {
                "status": "error",
                "message": f"Unknown agent: {agent_name}"
            }
        
        # Process task with the selected agent
        try:
            result = agent.process_task(task)
            result["routed_to"] = agent_name
            return result
        except Exception as e:
            logger.error(f"Error processing task with {agent_name}: {str(e)}")
            return {
                "status": "error",
                "agent": agent_name,
                "message": str(e)
            }
    
    def execute_migration_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a complete migration plan.
        
        Args:
            plan: Migration plan with list of tasks
            
        Returns:
            Execution results
        """
        tasks = plan.get("tasks", [])
        results = []
        
        logger.info(f"Executing migration plan with {len(tasks)} tasks")
        
        for i, task in enumerate(tasks):
            logger.info(f"Executing task {i+1}/{len(tasks)}: {task.get('description', 'Unknown')}")
            
            result = self.process_task(task)
            results.append({
                "task_number": i + 1,
                "task": task,
                "result": result
            })
            
            # Stop if critical error
            if result.get("status") == "error" and task.get("critical", False):
                logger.error(f"Critical task failed, stopping execution")
                break
        
        # Generate summary
        successful = sum(1 for r in results if r["result"].get("status") == "success")
        failed = sum(1 for r in results if r["result"].get("status") == "error")
        
        return {
            "status": "success" if failed == 0 else "partial",
            "total_tasks": len(tasks),
            "successful": successful,
            "failed": failed,
            "results": results
        }
