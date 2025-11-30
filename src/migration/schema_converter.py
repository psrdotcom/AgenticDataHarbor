"""Schema converter for Oracle to PostgreSQL DDL conversion."""

import re
import logging
from typing import List

from src.migration.type_mapper import TypeMapper


logger = logging.getLogger(__name__)


class SchemaConverter:
    """Converts Oracle DDL to PostgreSQL DDL."""
    
    def __init__(self):
        """Initialize schema converter."""
        self.type_mapper = TypeMapper()
    
    def convert_ddl(self, oracle_ddl: str) -> str:
        """Convert Oracle DDL to PostgreSQL DDL.
        
        Args:
            oracle_ddl: Oracle DDL statement
            
        Returns:
            PostgreSQL DDL statement
        """
        # Start with the original DDL
        pg_ddl = oracle_ddl
        
        # Convert data types
        pg_ddl = self._convert_types(pg_ddl)
        
        # Remove Oracle-specific syntax
        pg_ddl = self._remove_oracle_syntax(pg_ddl)
        
        # Convert constraints
        pg_ddl = self._convert_constraints(pg_ddl)
        
        return pg_ddl
    
    def _convert_types(self, ddl: str) -> str:
        """Convert Oracle data types to PostgreSQL.
        
        Args:
            ddl: DDL statement
            
        Returns:
            DDL with converted types
        """
        # Pattern to match column definitions
        # Format: column_name TYPE(size) or column_name TYPE
        
        # VARCHAR2(size) -> VARCHAR(size)
        ddl = re.sub(r'\bVARCHAR2\s*\((\d+)\)', r'VARCHAR(\1)', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\bNVARCHAR2\s*\((\d+)\)', r'VARCHAR(\1)', ddl, flags=re.IGNORECASE)
        
        # NUMBER -> NUMERIC
        ddl = re.sub(r'\bNUMBER\s*\((\d+),\s*(\d+)\)', r'NUMERIC(\1,\2)', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\bNUMBER\s*\((\d+)\)', r'NUMERIC(\1)', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\bNUMBER\b', r'NUMERIC', ddl, flags=re.IGNORECASE)
        
        # DATE -> TIMESTAMP
        ddl = re.sub(r'\bDATE\b', r'TIMESTAMP', ddl, flags=re.IGNORECASE)
        
        # CLOB -> TEXT
        ddl = re.sub(r'\bCLOB\b', r'TEXT', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\bNCLOB\b', r'TEXT', ddl, flags=re.IGNORECASE)
        
        # BLOB -> BYTEA
        ddl = re.sub(r'\bBLOB\b', r'BYTEA', ddl, flags=re.IGNORECASE)
        
        # RAW -> BYTEA
        ddl = re.sub(r'\bRAW\s*\(\d+\)', r'BYTEA', ddl, flags=re.IGNORECASE)
        
        return ddl
    
    def _remove_oracle_syntax(self, ddl: str) -> str:
        """Remove Oracle-specific syntax.
        
        Args:
            ddl: DDL statement
            
        Returns:
            DDL without Oracle-specific syntax
        """
        # Remove TABLESPACE clause
        ddl = re.sub(r'\s+TABLESPACE\s+\w+', '', ddl, flags=re.IGNORECASE)
        
        # Remove STORAGE clause
        ddl = re.sub(r'\s+STORAGE\s*\([^)]+\)', '', ddl, flags=re.IGNORECASE)
        
        # Remove PCTFREE, PCTUSED
        ddl = re.sub(r'\s+PCTFREE\s+\d+', '', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\s+PCTUSED\s+\d+', '', ddl, flags=re.IGNORECASE)
        
        # Remove INITRANS, MAXTRANS
        ddl = re.sub(r'\s+INITRANS\s+\d+', '', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\s+MAXTRANS\s+\d+', '', ddl, flags=re.IGNORECASE)
        
        # Remove ENABLE/DISABLE keywords (keep constraint logic)
        ddl = re.sub(r'\s+ENABLE\b', '', ddl, flags=re.IGNORECASE)
        ddl = re.sub(r'\s+DISABLE\b', '', ddl, flags=re.IGNORECASE)
        
        return ddl
    
    def _convert_constraints(self, ddl: str) -> str:
        """Convert Oracle constraints to PostgreSQL.
        
        Args:
            ddl: DDL statement
            
        Returns:
            DDL with converted constraints
        """
        # PostgreSQL uses similar constraint syntax, minimal changes needed
        
        # USING INDEX clause (remove it)
        ddl = re.sub(r'\s+USING\s+INDEX\s+[^,)]+', '', ddl, flags=re.IGNORECASE)
        
        return ddl
    
    def convert_sequence(self, oracle_sequence: str) -> str:
        """Convert Oracle sequence to PostgreSQL sequence.
        
        Args:
            oracle_sequence: Oracle sequence DDL
            
        Returns:
            PostgreSQL sequence DDL
        """
        # Basic conversion - Oracle and PostgreSQL sequences are similar
        pg_sequence = oracle_sequence
        
        # Remove Oracle-specific options
        pg_sequence = re.sub(r'\s+CACHE\s+\d+', '', pg_sequence, flags=re.IGNORECASE)
        pg_sequence = re.sub(r'\s+ORDER\b', '', pg_sequence, flags=re.IGNORECASE)
        pg_sequence = re.sub(r'\s+NOORDER\b', '', pg_sequence, flags=re.IGNORECASE)
        
        return pg_sequence
    
    def convert_index(self, oracle_index: str) -> str:
        """Convert Oracle index to PostgreSQL index.
        
        Args:
            oracle_index: Oracle index DDL
            
        Returns:
            PostgreSQL index DDL
        """
        pg_index = oracle_index
        
        # Remove Oracle-specific index options
        pg_index = re.sub(r'\s+TABLESPACE\s+\w+', '', pg_index, flags=re.IGNORECASE)
        pg_index = re.sub(r'\s+PCTFREE\s+\d+', '', pg_index, flags=re.IGNORECASE)
        pg_index = re.sub(r'\s+COMPUTE\s+STATISTICS', '', pg_index, flags=re.IGNORECASE)
        
        return pg_index
