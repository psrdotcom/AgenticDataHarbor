"""Validation agent using Google ADK."""

import logging
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent, AgentRole, Tool
from src.migration.db_connector import DatabaseConnector


logger = logging.getLogger(__name__)


class ValidationAgent(BaseAgent):
    """Agent specialized in validating database migrations."""
    
    def __init__(self, db_connector: Optional[DatabaseConnector] = None):
        """Initialize Validation Agent.
        
        Args:
            db_connector: Database connector instance
        """
        # Define tools for validation
        tools = [
            Tool(
                name="compare_row_counts",
                description="Compare row counts between Oracle and PostgreSQL tables",
                parameters={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Table name to compare"
                        }
                    },
                    "required": ["table_name"]
                },
                function=self._compare_row_counts
            ),
            Tool(
                name="validate_schema_structure",
                description="Validate that PostgreSQL schema matches Oracle schema structure",
                parameters={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Table name to validate"
                        }
                    },
                    "required": ["table_name"]
                },
                function=self._validate_schema
            ),
            Tool(
                name="sample_data_comparison",
                description="Compare sample data between Oracle and PostgreSQL",
                parameters={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Table name"
                        },
                        "sample_size": {
                            "type": "integer",
                            "description": "Number of rows to sample"
                        }
                    },
                    "required": ["table_name"]
                },
                function=self._sample_data_comparison
            )
        ]
        
        super().__init__(role=AgentRole.VALIDATION, tools=tools)
        
        self.db_connector = db_connector
    
    def _compare_row_counts(self, table_name: str) -> Dict[str, Any]:
        """Compare row counts between Oracle and PostgreSQL.
        
        Args:
            table_name: Table name
            
        Returns:
            Comparison result
        """
        if not self.db_connector:
            return {"error": "Database connector not initialized"}
        
        try:
            oracle_count = self.db_connector.get_oracle_row_count(table_name)
            pg_count = self.db_connector.get_postgresql_row_count(table_name)
            
            return {
                "table": table_name,
                "oracle_count": oracle_count,
                "postgresql_count": pg_count,
                "match": oracle_count == pg_count,
                "difference": abs(oracle_count - pg_count)
            }
        except Exception as e:
            logger.error(f"Error comparing row counts for {table_name}: {str(e)}")
            return {"error": str(e)}
    
    def _validate_schema(self, table_name: str) -> Dict[str, Any]:
        """Validate schema structure.
        
        Args:
            table_name: Table name
            
        Returns:
            Validation result
        """
        if not self.db_connector:
            return {"error": "Database connector not initialized"}
        
        try:
            oracle_schema = self.db_connector.get_oracle_table_schema(table_name)
            pg_schema = self.db_connector.get_postgresql_table_schema(table_name)
            
            # Compare column counts
            oracle_cols = len(oracle_schema.get("columns", []))
            pg_cols = len(pg_schema.get("columns", []))
            
            return {
                "table": table_name,
                "oracle_columns": oracle_cols,
                "postgresql_columns": pg_cols,
                "columns_match": oracle_cols == pg_cols,
                "oracle_schema": oracle_schema,
                "postgresql_schema": pg_schema
            }
        except Exception as e:
            logger.error(f"Error validating schema for {table_name}: {str(e)}")
            return {"error": str(e)}
    
    def _sample_data_comparison(self, table_name: str, sample_size: int = 100) -> Dict[str, Any]:
        """Compare sample data.
        
        Args:
            table_name: Table name
            sample_size: Number of rows to sample
            
        Returns:
            Comparison result
        """
        if not self.db_connector:
            return {"error": "Database connector not initialized"}
        
        try:
            oracle_sample = self.db_connector.get_oracle_sample_data(table_name, sample_size)
            pg_sample = self.db_connector.get_postgresql_sample_data(table_name, sample_size)
            
            # Simple comparison (in production, would be more sophisticated)
            matches = sum(1 for o, p in zip(oracle_sample, pg_sample) if o == p)
            
            return {
                "table": table_name,
                "sample_size": sample_size,
                "matches": matches,
                "match_percentage": (matches / sample_size * 100) if sample_size > 0 else 0
            }
        except Exception as e:
            logger.error(f"Error comparing sample data for {table_name}: {str(e)}")
            return {"error": str(e)}
    
    def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process validation task.
        
        Args:
            task: Task dictionary with:
                - tables: List of tables to validate
                - checks: List of validation checks to perform
                
        Returns:
            Validation result dictionary
        """
        tables = task.get("tables", [])
        checks = task.get("checks", ["row_count", "schema", "sample_data"])
        
        logger.info(f"ValidationAgent validating {len(tables)} tables")
        
        try:
            validation_results = []
            issues = []
            
            for table in tables:
                table_result = {
                    "table": table,
                    "checks": {}
                }
                
                # Row count check
                if "row_count" in checks:
                    row_count_result = self._compare_row_counts(table)
                    table_result["checks"]["row_count"] = row_count_result
                    
                    if not row_count_result.get("match", False):
                        issues.append({
                            "table": table,
                            "check": "row_count",
                            "issue": f"Row count mismatch: Oracle={row_count_result.get('oracle_count')}, PostgreSQL={row_count_result.get('postgresql_count')}"
                        })
                
                # Schema check
                if "schema" in checks:
                    schema_result = self._validate_schema(table)
                    table_result["checks"]["schema"] = schema_result
                    
                    if not schema_result.get("columns_match", False):
                        issues.append({
                            "table": table,
                            "check": "schema",
                            "issue": f"Column count mismatch"
                        })
                
                # Sample data check
                if "sample_data" in checks:
                    sample_result = self._sample_data_comparison(table, 100)
                    table_result["checks"]["sample_data"] = sample_result
                    
                    if sample_result.get("match_percentage", 0) < 95:
                        issues.append({
                            "table": table,
                            "check": "sample_data",
                            "issue": f"Sample data match only {sample_result.get('match_percentage')}%"
                        })
                
                validation_results.append(table_result)
            
            # Generate quality assessment using LLM
            prompt = f"""
            Analyze the following validation results and provide a quality assessment:
            
            Tables validated: {len(tables)}
            Issues found: {len(issues)}
            
            Validation Results:
            {validation_results}
            
            Issues:
            {issues}
            
            Provide:
            1. Overall migration quality rating (EXCELLENT/GOOD/FAIR/POOR)
            2. Summary of findings
            3. Recommendations for any issues found
            """
            
            assessment = self.call_llm(prompt)
            
            return {
                "status": "success",
                "tables_validated": len(tables),
                "issues_found": len(issues),
                "validation_results": validation_results,
                "issues": issues,
                "quality_assessment": assessment
            }
            
        except Exception as e:
            logger.error(f"Error in ValidationAgent.process_task: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
