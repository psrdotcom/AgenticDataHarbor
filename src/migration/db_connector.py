"""Database connector for Oracle and PostgreSQL."""

import logging
from typing import Any, Dict, List, Optional, Tuple
import cx_Oracle
import psycopg2
from psycopg2.extras import execute_batch

from src.config import get_config


logger = logging.getLogger(__name__)


class DatabaseConnector:
    """Manages connections to Oracle and PostgreSQL databases."""
    
    def __init__(self):
        """Initialize database connector."""
        self.config = get_config()
        self.oracle_config = self.config.get_oracle_config()
        self.pg_config = self.config.get_postgresql_config()
        
        self._oracle_conn: Optional[cx_Oracle.Connection] = None
        self._pg_conn: Optional[psycopg2.extensions.connection] = None
    
    def connect_oracle(self) -> cx_Oracle.Connection:
        """Connect to Oracle database.
        
        Returns:
            Oracle connection
        """
        if self._oracle_conn is None or not self._oracle_conn.ping():
            dsn = cx_Oracle.makedsn(
                self.oracle_config.host,
                self.oracle_config.port,
                service_name=self.oracle_config.service_name
            )
            
            self._oracle_conn = cx_Oracle.connect(
                user=self.oracle_config.user,
                password=self.oracle_config.password,
                dsn=dsn,
                encoding=self.oracle_config.encoding
            )
            
            logger.info(f"Connected to Oracle: {self.oracle_config.host}:{self.oracle_config.port}/{self.oracle_config.service_name}")
        
        return self._oracle_conn
    
    def connect_postgresql(self) -> psycopg2.extensions.connection:
        """Connect to PostgreSQL database.
        
        Returns:
            PostgreSQL connection
        """
        if self._pg_conn is None or self._pg_conn.closed:
            self._pg_conn = psycopg2.connect(
                host=self.pg_config.host,
                port=self.pg_config.port,
                database=self.pg_config.database,
                user=self.pg_config.user,
                password=self.pg_config.password
            )
            
            logger.info(f"Connected to PostgreSQL: {self.pg_config.host}:{self.pg_config.port}/{self.pg_config.database}")
        
        return self._pg_conn
    
    def get_tables(self, schema: str = None) -> List[str]:
        """Get list of tables from Oracle.
        
        Args:
            schema: Schema name (defaults to current user)
            
        Returns:
            List of table names
        """
        conn = self.connect_oracle()
        cursor = conn.cursor()
        
        if schema:
            query = "SELECT table_name FROM all_tables WHERE owner = :schema ORDER BY table_name"
            cursor.execute(query, {"schema": schema.upper()})
        else:
            query = "SELECT table_name FROM user_tables ORDER BY table_name"
            cursor.execute(query)
        
        tables = [row[0] for row in cursor.fetchall()]
        cursor.close()
        
        return tables
    
    def get_columns(self, schema: str, table: str) -> List[Dict[str, Any]]:
        """Get column information for a table.
        
        Args:
            schema: Schema name
            table: Table name
            
        Returns:
            List of column dictionaries
        """
        conn = self.connect_oracle()
        cursor = conn.cursor()
        
        query = """
            SELECT column_name, data_type, data_length, data_precision, data_scale, nullable
            FROM all_tab_columns
            WHERE owner = :schema AND table_name = :table
            ORDER BY column_id
        """
        
        cursor.execute(query, {"schema": schema.upper(), "table": table.upper()})
        
        columns = []
        for row in cursor.fetchall():
            columns.append({
                "name": row[0],
                "type": row[1],
                "length": row[2],
                "precision": row[3],
                "scale": row[4],
                "nullable": row[5] == 'Y'
            })
        
        cursor.close()
        return columns
    
    def get_constraints(self, schema: str, table: str) -> List[Dict[str, Any]]:
        """Get constraints for a table.
        
        Args:
            schema: Schema name
            table: Table name
            
        Returns:
            List of constraint dictionaries
        """
        conn = self.connect_oracle()
        cursor = conn.cursor()
        
        query = """
            SELECT constraint_name, constraint_type, search_condition
            FROM all_constraints
            WHERE owner = :schema AND table_name = :table
        """
        
        cursor.execute(query, {"schema": schema.upper(), "table": table.upper()})
        
        constraints = []
        for row in cursor.fetchall():
            constraints.append({
                "name": row[0],
                "type": row[1],
                "condition": row[2]
            })
        
        cursor.close()
        return constraints
    
    def get_indexes(self, schema: str, table: str) -> List[Dict[str, Any]]:
        """Get indexes for a table.
        
        Args:
            schema: Schema name
            table: Table name
            
        Returns:
            List of index dictionaries
        """
        conn = self.connect_oracle()
        cursor = conn.cursor()
        
        query = """
            SELECT index_name, uniqueness
            FROM all_indexes
            WHERE owner = :schema AND table_name = :table
        """
        
        cursor.execute(query, {"schema": schema.upper(), "table": table.upper()})
        
        indexes = []
        for row in cursor.fetchall():
            indexes.append({
                "name": row[0],
                "unique": row[1] == 'UNIQUE'
            })
        
        cursor.close()
        return indexes
    
    def get_row_count(self, table: str, schema: str = None) -> int:
        """Get row count for an Oracle table.
        
        Args:
            table: Table name
            schema: Optional schema name
            
        Returns:
            Row count
        """
        conn = self.connect_oracle()
        cursor = conn.cursor()
        
        if schema:
            query = f"SELECT COUNT(*) FROM {schema}.{table}"
        else:
            query = f"SELECT COUNT(*) FROM {table}"
        
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        
        return count
    
    def get_oracle_row_count(self, table: str) -> int:
        """Get row count from Oracle table."""
        return self.get_row_count(table)
    
    def get_postgresql_row_count(self, table: str) -> int:
        """Get row count from PostgreSQL table.
        
        Args:
            table: Table name
            
        Returns:
            Row count
        """
        conn = self.connect_postgresql()
        cursor = conn.cursor()
        
        query = f"SELECT COUNT(*) FROM {table}"
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        
        return count
    
    def execute_postgresql(self, sql: str) -> None:
        """Execute SQL on PostgreSQL.
        
        Args:
            sql: SQL statement to execute
        """
        conn = self.connect_postgresql()
        cursor = conn.cursor()
        
        try:
            cursor.execute(sql)
            conn.commit()
            logger.info(f"Executed SQL on PostgreSQL")
        except Exception as e:
            conn.rollback()
            logger.error(f"Error executing SQL: {str(e)}")
            raise
        finally:
            cursor.close()
    
    def fetch_data_batch(
        self,
        table: str,
        batch_size: int,
        offset: int,
        schema: str = None
    ) -> List[Tuple]:
        """Fetch a batch of data from Oracle table.
        
        Args:
            table: Table name
            batch_size: Number of rows to fetch
            offset: Offset for pagination
            schema: Optional schema name
            
        Returns:
            List of row tuples
        """
        conn = self.connect_oracle()
        cursor = conn.cursor()
        
        if schema:
            query = f"SELECT * FROM {schema}.{table} OFFSET {offset} ROWS FETCH NEXT {batch_size} ROWS ONLY"
        else:
            query = f"SELECT * FROM {table} OFFSET {offset} ROWS FETCH NEXT {batch_size} ROWS ONLY"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        
        return rows
    
    def insert_data_batch(self, table: str, columns: List[str], data: List[Tuple]) -> None:
        """Insert batch of data into PostgreSQL.
        
        Args:
            table: Table name
            columns: Column names
            data: List of row tuples
        """
        if not data:
            return
        
        conn = self.connect_postgresql()
        cursor = conn.cursor()
        
        placeholders = ', '.join(['%s'] * len(columns))
        column_names = ', '.join(columns)
        query = f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})"
        
        try:
            execute_batch(cursor, query, data)
            conn.commit()
            logger.debug(f"Inserted {len(data)} rows into {table}")
        except Exception as e:
            conn.rollback()
            logger.error(f"Error inserting data: {str(e)}")
            raise
        finally:
            cursor.close()
    
    def get_oracle_table_schema(self, table: str) -> Dict[str, Any]:
        """Get Oracle table schema."""
        # Simplified version
        return {"columns": self.get_columns(None, table)}
    
    def get_postgresql_table_schema(self, table: str) -> Dict[str, Any]:
        """Get PostgreSQL table schema."""
        # Simplified version
        conn = self.connect_postgresql()
        cursor = conn.cursor()
        
        query = """
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = %s
            ORDER BY ordinal_position
        """
        
        cursor.execute(query, (table.lower(),))
        columns = [{"name": row[0], "type": row[1]} for row in cursor.fetchall()]
        cursor.close()
        
        return {"columns": columns}
    
    def get_oracle_sample_data(self, table: str, sample_size: int) -> List[Tuple]:
        """Get sample data from Oracle table."""
        return self.fetch_data_batch(table, sample_size, 0)
    
    def get_postgresql_sample_data(self, table: str, sample_size: int) -> List[Tuple]:
        """Get sample data from PostgreSQL table."""
        conn = self.connect_postgresql()
        cursor = conn.cursor()
        
        query = f"SELECT * FROM {table} LIMIT {sample_size}"
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        
        return rows
    
    def close(self) -> None:
        """Close all database connections."""
        if self._oracle_conn:
            self._oracle_conn.close()
            logger.info("Closed Oracle connection")
        
        if self._pg_conn:
            self._pg_conn.close()
            logger.info("Closed PostgreSQL connection")
