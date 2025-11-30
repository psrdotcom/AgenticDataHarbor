"""Natural language planner for migration tasks."""

import logging
import json
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

import google.generativeai as genai

from src.config import get_config


logger = logging.getLogger(__name__)


class MigrationTask(BaseModel):
    """Represents a single migration task."""
    description: str
    agent: str  # schema, data, validation, or query
    action: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    critical: bool = False


class MigrationPlan(BaseModel):
    """Represents a complete migration plan."""
    intent: str
    tasks: List[MigrationTask]
    estimated_duration: Optional[str] = None
    notes: Optional[str] = None


class NaturalLanguagePlanner:
    """Converts natural language requests into structured migration plans."""
    
    def __init__(self):
        """Initialize natural language planner."""
        self.config = get_config()
        self.model_config = self.config.get_model_config()
        
        # Initialize Gemini model
        self._initialize_model()
    
    def _initialize_model(self) -> None:
        """Initialize the Gemini model."""
        import os
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Gemini API key not found")
        
        genai.configure(api_key=api_key)
        
        self.model = genai.GenerativeModel(
            model_name=self.model_config.model_name,
            generation_config=genai.GenerationConfig(
                temperature=0.3,  # Lower temperature for more deterministic planning
                max_output_tokens=self.model_config.max_output_tokens
            )
        )
    
    def create_plan(self, user_request: str) -> MigrationPlan:
        """Create a migration plan from natural language request.
        
        Args:
            user_request: Natural language migration request
            
        Returns:
            Structured migration plan
        """
        logger.info(f"Creating migration plan for request: {user_request}")
        
        prompt = f"""
        You are a database migration planning expert. Convert the following natural language request into a structured migration plan.
        
        User Request: {user_request}
        
        Available agents:
        - schema: Handles schema migration, DDL conversion, table structure
        - data: Handles data migration, batch transfers
        - validation: Handles validation, quality checks
        - query: Handles SQL query conversion
        
        Available actions:
        - For schema agent: analyze, convert, migrate
        - For data agent: migrate
        - For validation agent: validate
        - For query agent: convert
        
        Create a JSON plan with the following structure:
        {{
            "intent": "Brief description of what the user wants to accomplish",
            "tasks": [
                {{
                    "description": "Human-readable task description",
                    "agent": "agent name (schema/data/validation/query)",
                    "action": "action to perform",
                    "parameters": {{
                        "schema_name": "schema name if applicable",
                        "tables": ["list of tables if applicable"],
                        "batch_size": 1000,
                        "checks": ["validation checks if applicable"]
                    }},
                    "critical": true/false
                }}
            ],
            "estimated_duration": "Estimated time to complete",
            "notes": "Any important notes or warnings"
        }}
        
        Common migration workflows:
        1. Full migration: schema analyze → schema migrate → data migrate → validation validate
        2. Schema only: schema analyze → schema migrate
        3. Data only: data migrate
        4. Query conversion: query convert
        
        Respond with ONLY the JSON plan, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Extract JSON from response
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            
            # Parse JSON
            plan_dict = json.loads(response_text)
            
            # Create MigrationPlan object
            plan = MigrationPlan(**plan_dict)
            
            logger.info(f"Created plan with {len(plan.tasks)} tasks")
            
            return plan
            
        except Exception as e:
            logger.error(f"Error creating migration plan: {str(e)}")
            
            # Fallback: create a simple plan
            return self._create_fallback_plan(user_request)
    
    def _create_fallback_plan(self, user_request: str) -> MigrationPlan:
        """Create a fallback plan if LLM fails.
        
        Args:
            user_request: User request
            
        Returns:
            Basic migration plan
        """
        # Simple keyword-based planning
        request_lower = user_request.lower()
        
        tasks = []
        
        if "query" in request_lower or "convert" in request_lower:
            tasks.append(MigrationTask(
                description="Convert SQL query",
                agent="query",
                action="convert",
                parameters={}
            ))
        else:
            # Default full migration
            tasks = [
                MigrationTask(
                    description="Analyze Oracle schema",
                    agent="schema",
                    action="analyze",
                    parameters={"schema_name": ""},
                    critical=True
                ),
                MigrationTask(
                    description="Migrate schema to PostgreSQL",
                    agent="schema",
                    action="migrate",
                    parameters={"schema_name": ""},
                    critical=True
                ),
                MigrationTask(
                    description="Migrate data to PostgreSQL",
                    agent="data",
                    action="migrate",
                    parameters={"tables": [], "batch_size": 1000}
                ),
                MigrationTask(
                    description="Validate migration",
                    agent="validation",
                    action="validate",
                    parameters={"tables": [], "checks": ["row_count", "schema", "sample_data"]}
                )
            ]
        
        return MigrationPlan(
            intent=user_request,
            tasks=tasks,
            notes="This is a fallback plan. Please review and adjust as needed."
        )
    
    def plan_to_cli_command(self, plan: MigrationPlan) -> str:
        """Convert a migration plan to equivalent CLI command.
        
        Args:
            plan: Migration plan
            
        Returns:
            CLI command string
        """
        # Simplified CLI command generation
        if len(plan.tasks) == 1 and plan.tasks[0].agent == "query":
            return "python cli/migrate.py --convert-query \"<your query>\""
        
        # Check if schema-only
        schema_only = all(task.agent == "schema" for task in plan.tasks)
        if schema_only:
            return "python cli/migrate.py --schema-only"
        
        # Check if data-only
        data_only = all(task.agent in ["data", "validation"] for task in plan.tasks)
        if data_only:
            return "python cli/migrate.py --data-only"
        
        # Full migration
        return "python cli/migrate.py --source oracle --target postgres --validate"
