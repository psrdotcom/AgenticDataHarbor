"""Schema migration agent using Google ADK."""

import logging
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent, AgentRole, Tool
from src.migration.schema_converter import SchemaConverter
from src.migration.db_connector import DatabaseConnector


logger = logging.getLogger(__name__)


class SchemaAgent(BaseAgent):
    """Agent specialized in schema migration from Oracle to PostgreSQL."""
    
    def __init__(self, db_connector: Optional[DatabaseConnector] = None):
        """Initialize Schema Agent.
        
        Args:
            db_connector: Database connector instance
        """
        # Define tools for schema analysis
        tools = [
            Tool(
                name="analyze_oracle_schema",
                description="Analyze Oracle database schema structure including tables, columns, constraints, and indexes",
                parameters={
                    "type": "object",
                    "properties": {
                        "schema_name": {
                            "type": "string",
                            "description": "Oracle schema name to analyze"
                        }
                    },
                    "required": ["schema_name"]
                },
                function=self._analyze_schema
            ),
            Tool(
                name="convert_table_ddl",
                description="Convert Oracle table DDL to PostgreSQL DDL",
                parameters={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Table name to convert"
                        },
                        "oracle_ddl": {
                            "type": "string",
                            "description": "Oracle DDL statement"
                        }
                    },
                    "required": ["table_name", "oracle_ddl"]
                },
                function=self._convert_ddl
            )
        ]
        
        super().__init__(role=AgentRole.SCHEMA, tools=tools)
        
        self.db_connector = db_connector
        self.schema_converter = SchemaConverter()
    
    def _analyze_schema(self, schema_name: str) -> Dict[str, Any]:
        """Analyze Oracle schema structure.
        
        Args:
            schema_name: Schema name to analyze
            
        Returns:
            Schema analysis results
        """
        if not self.db_connector:
            return {"error": "Database connector not initialized"}
        
        try:
            # Get schema metadata
            tables = self.db_connector.get_tables(schema_name)
            
            analysis = {
                "schema_name": schema_name,
                "table_count": len(tables),
                "tables": []
            }
            
            for table in tables:
                table_info = {
                    "name": table,
                    "columns": self.db_connector.get_columns(schema_name, table),
                    "constraints": self.db_connector.get_constraints(schema_name, table),
                    "indexes": self.db_connector.get_indexes(schema_name, table)
                }
                analysis["tables"].append(table_info)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing schema: {str(e)}")
            return {"error": str(e)}
    
    def _convert_ddl(self, table_name: str, oracle_ddl: str) -> str:
        """Convert Oracle DDL to PostgreSQL.
        
        Args:
            table_name: Table name
            oracle_ddl: Oracle DDL statement
            
        Returns:
            PostgreSQL DDL statement
        """
        try:
            return self.schema_converter.convert_ddl(oracle_ddl)
        except Exception as e:
            logger.error(f"Error converting DDL for {table_name}: {str(e)}")
            return f"-- Error: {str(e)}"
    
    def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process schema migration task.
        
        Args:
            task: Task dictionary with:
                - action: 'analyze', 'convert', or 'migrate'
                - schema_name: Oracle schema name
                - tables: Optional list of specific tables
                
        Returns:
            Result dictionary with migration results
        """
        action = task.get("action", "migrate")
        schema_name = task.get("schema_name", "")
        tables = task.get("tables", [])
        
        logger.info(f"SchemaAgent processing task: {action} for schema {schema_name}")
        
        try:
            if action == "analyze":
                # Analyze schema structure
                analysis = self._analyze_schema(schema_name)
                
                # Use LLM to provide insights
                prompt = f"""
                Analyze the following Oracle schema structure and provide insights:
                
                {analysis}
                
                Provide:
                1. Summary of schema complexity
                2. Potential migration challenges
                3. Recommendations for PostgreSQL conversion
                """
                
                insights = self.call_llm(prompt)
                
                return {
                    "status": "success",
                    "action": "analyze",
                    "analysis": analysis,
                    "insights": insights
                }
            
            elif action == "convert":
                # Convert schema to PostgreSQL DDL
                analysis = self._analyze_schema(schema_name)
                
                converted_ddl = []
                for table_info in analysis.get("tables", []):
                    if not tables or table_info["name"] in tables:
                        # Generate Oracle DDL (simplified)
                        oracle_ddl = self._generate_oracle_ddl(table_info)
                        
                        # Convert to PostgreSQL
                        pg_ddl = self.schema_converter.convert_ddl(oracle_ddl)
                        
                        converted_ddl.append({
                            "table": table_info["name"],
                            "oracle_ddl": oracle_ddl,
                            "postgresql_ddl": pg_ddl
                        })
                
                return {
                    "status": "success",
                    "action": "convert",
                    "schema_name": schema_name,
                    "converted_tables": len(converted_ddl),
                    "ddl": converted_ddl
                }
            
            elif action == "migrate":
                # Full schema migration
                logger.info(f"Migrating schema {schema_name}")
                
                # Analyze
                analysis = self._analyze_schema(schema_name)
                
                # Convert and execute
                migrated_tables = []
                errors = []
                
                for table_info in analysis.get("tables", []):
                    if not tables or table_info["name"] in tables:
                        try:
                            # Generate and convert DDL
                            oracle_ddl = self._generate_oracle_ddl(table_info)
                            pg_ddl = self.schema_converter.convert_ddl(oracle_ddl)
                            
                            # Execute on PostgreSQL
                            if self.db_connector:
                                self.db_connector.execute_postgresql(pg_ddl)
                            
                            migrated_tables.append(table_info["name"])
                            
                        except Exception as e:
                            logger.error(f"Error migrating table {table_info['name']}: {str(e)}")
                            errors.append({
                                "table": table_info["name"],
                                "error": str(e)
                            })
                
                return {
                    "status": "success" if not errors else "partial",
                    "action": "migrate",
                    "schema_name": schema_name,
                    "migrated_tables": migrated_tables,
                    "errors": errors
                }
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown action: {action}"
                }
                
        except Exception as e:
            logger.error(f"Error in SchemaAgent.process_task: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _generate_oracle_ddl(self, table_info: Dict[str, Any]) -> str:
        """Generate Oracle DDL from table info.
        
        Args:
            table_info: Table information dictionary
            
        Returns:
            Oracle DDL statement
        """
        table_name = table_info["name"]
        columns = table_info.get("columns", [])
        
        # Build CREATE TABLE statement
        ddl_lines = [f"CREATE TABLE {table_name} ("]
        
        column_defs = []
        for col in columns:
            col_def = f"  {col['name']} {col['type']}"
            if not col.get('nullable', True):
                col_def += " NOT NULL"
            column_defs.append(col_def)
        
        ddl_lines.append(",\n".join(column_defs))
        ddl_lines.append(");")
        
        return "\n".join(ddl_lines)
