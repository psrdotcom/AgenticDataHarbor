"""Data migrator for batch data transfer."""

import logging
from typing import Any, Dict, List, Optional

from src.migration.db_connector import DatabaseConnector
from src.config import get_config


logger = logging.getLogger(__name__)


class DataMigrator:
    """Handles batch data migration from Oracle to PostgreSQL."""
    
    def __init__(self, db_connector: DatabaseConnector):
        """Initialize data migrator.
        
        Args:
            db_connector: Database connector instance
        """
        self.db_connector = db_connector
        self.config = get_config()
        self.migration_config = self.config.get_migration_config()
    
    def migrate_table(
        self,
        table_name: str,
        batch_size: Optional[int] = None,
        schema: Optional[str] = None
    ) -> Dict[str, Any]:
        """Migrate data from Oracle table to PostgreSQL table.
        
        Args:
            table_name: Table name
            batch_size: Batch size (defaults to config value)
            schema: Oracle schema name
            
        Returns:
            Migration result dictionary
        """
        if batch_size is None:
            batch_size = self.migration_config.batch_size
        
        logger.info(f"Starting data migration for table {table_name} with batch size {batch_size}")
        
        try:
            # Get total row count
            total_rows = self.db_connector.get_row_count(table_name, schema)
            logger.info(f"Total rows to migrate: {total_rows}")
            
            # Get column names
            columns = self.db_connector.get_columns(schema, table_name)
            column_names = [col["name"] for col in columns]
            
            # Migrate in batches
            migrated_rows = 0
            offset = 0
            errors = []
            
            while offset < total_rows:
                try:
                    # Fetch batch from Oracle
                    batch_data = self.db_connector.fetch_data_batch(
                        table_name,
                        batch_size,
                        offset,
                        schema
                    )
                    
                    if not batch_data:
                        break
                    
                    # Insert batch into PostgreSQL
                    self.db_connector.insert_data_batch(
                        table_name.lower(),  # PostgreSQL uses lowercase by default
                        column_names,
                        batch_data
                    )
                    
                    migrated_rows += len(batch_data)
                    offset += batch_size
                    
                    logger.info(f"Migrated {migrated_rows}/{total_rows} rows for {table_name}")
                    
                except Exception as e:
                    logger.error(f"Error migrating batch at offset {offset}: {str(e)}")
                    errors.append({
                        "offset": offset,
                        "error": str(e)
                    })
                    
                    # Continue with next batch
                    offset += batch_size
            
            return {
                "table": table_name,
                "total_rows": total_rows,
                "rows_migrated": migrated_rows,
                "errors": errors,
                "status": "success" if not errors else "partial"
            }
            
        except Exception as e:
            logger.error(f"Error migrating table {table_name}: {str(e)}")
            return {
                "table": table_name,
                "error": str(e),
                "status": "error"
            }
    
    def migrate_tables(
        self,
        tables: List[str],
        batch_size: Optional[int] = None,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Migrate multiple tables.
        
        Args:
            tables: List of table names
            batch_size: Batch size
            schema: Oracle schema name
            
        Returns:
            List of migration results
        """
        results = []
        
        for table in tables:
            result = self.migrate_table(table, batch_size, schema)
            results.append(result)
        
        return results
