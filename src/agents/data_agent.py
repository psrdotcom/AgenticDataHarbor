"""Data migration agent using Google ADK."""

import logging
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent, AgentRole, Tool
from src.migration.data_migrator import DataMigrator
from src.migration.db_connector import DatabaseConnector


logger = logging.getLogger(__name__)


class DataAgent(BaseAgent):
    """Agent specialized in data migration from Oracle to PostgreSQL."""
    
    def __init__(self, db_connector: Optional[DatabaseConnector] = None):
        """Initialize Data Agent.
        
        Args:
            db_connector: Database connector instance
        """
        # Define tools for data migration
        tools = [
            Tool(
                name="get_row_count",
                description="Get row count for a table in Oracle database",
                parameters={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Table name"
                        }
                    },
                    "required": ["table_name"]
                },
                function=self._get_row_count
            ),
            Tool(
                name="migrate_table_data",
                description="Migrate data from Oracle table to PostgreSQL table",
                parameters={
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Table name to migrate"
                        },
                        "batch_size": {
                            "type": "integer",
                            "description": "Batch size for data transfer"
                        }
                    },
                    "required": ["table_name"]
                },
                function=self._migrate_table
            )
        ]
        
        super().__init__(role=AgentRole.DATA, tools=tools)
        
        self.db_connector = db_connector
        self.data_migrator = DataMigrator(db_connector) if db_connector else None
    
    def _get_row_count(self, table_name: str) -> int:
        """Get row count for a table.
        
        Args:
            table_name: Table name
            
        Returns:
            Row count
        """
        if not self.db_connector:
            return 0
        
        try:
            return self.db_connector.get_row_count(table_name)
        except Exception as e:
            logger.error(f"Error getting row count for {table_name}: {str(e)}")
            return 0
    
    def _migrate_table(self, table_name: str, batch_size: int = 1000) -> Dict[str, Any]:
        """Migrate table data.
        
        Args:
            table_name: Table name
            batch_size: Batch size
            
        Returns:
            Migration result
        """
        if not self.data_migrator:
            return {"error": "Data migrator not initialized"}
        
        try:
            result = self.data_migrator.migrate_table(table_name, batch_size)
            return result
        except Exception as e:
            logger.error(f"Error migrating table {table_name}: {str(e)}")
            return {"error": str(e)}
    
    def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process data migration task.
        
        Args:
            task: Task dictionary with:
                - action: 'migrate' or 'validate'
                - tables: List of tables to migrate
                - batch_size: Optional batch size
                
        Returns:
            Result dictionary
        """
        action = task.get("action", "migrate")
        tables = task.get("tables", [])
        batch_size = task.get("batch_size", 1000)
        
        logger.info(f"DataAgent processing task: {action} for {len(tables)} tables")
        
        try:
            if action == "migrate":
                results = []
                total_rows = 0
                errors = []
                
                for table in tables:
                    try:
                        # Get row count
                        row_count = self._get_row_count(table)
                        
                        # Migrate data
                        result = self._migrate_table(table, batch_size)
                        
                        if "error" not in result:
                            results.append({
                                "table": table,
                                "rows_migrated": result.get("rows_migrated", 0),
                                "status": "success"
                            })
                            total_rows += result.get("rows_migrated", 0)
                        else:
                            errors.append({
                                "table": table,
                                "error": result["error"]
                            })
                            
                    except Exception as e:
                        logger.error(f"Error migrating table {table}: {str(e)}")
                        errors.append({
                            "table": table,
                            "error": str(e)
                        })
                
                return {
                    "status": "success" if not errors else "partial",
                    "action": "migrate",
                    "tables_migrated": len(results),
                    "total_rows": total_rows,
                    "results": results,
                    "errors": errors
                }
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown action: {action}"
                }
                
        except Exception as e:
            logger.error(f"Error in DataAgent.process_task: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
