"""Type mapper for Oracle to PostgreSQL data type conversion."""

from typing import Dict, Optional


class TypeMapper:
    """Maps Oracle data types to PostgreSQL data types."""
    
    # Oracle to PostgreSQL type mapping
    TYPE_MAP = {
        # Numeric types
        "NUMBER": "NUMERIC",
        "INTEGER": "INTEGER",
        "INT": "INTEGER",
        "SMALLINT": "SMALLINT",
        "FLOAT": "DOUBLE PRECISION",
        "BINARY_FLOAT": "REAL",
        "BINARY_DOUBLE": "DOUBLE PRECISION",
        
        # Character types
        "VARCHAR2": "VARCHAR",
        "NVARCHAR2": "VARCHAR",
        "CHAR": "CHAR",
        "NCHAR": "CHAR",
        "CLOB": "TEXT",
        "NCLOB": "TEXT",
        "LONG": "TEXT",
        
        # Date/Time types
        "DATE": "TIMESTAMP",
        "TIMESTAMP": "TIMESTAMP",
        "TIMESTAMP WITH TIME ZONE": "TIMESTAMP WITH TIME ZONE",
        "TIMESTAMP WITH LOCAL TIME ZONE": "TIMESTAMP WITH TIME ZONE",
        
        # Binary types
        "RAW": "BYTEA",
        "LONG RAW": "BYTEA",
        "BLOB": "BYTEA",
        
        # Other types
        "ROWID": "TEXT",
        "UROWID": "TEXT",
    }
    
    @classmethod
    def map_type(
        cls,
        oracle_type: str,
        precision: Optional[int] = None,
        scale: Optional[int] = None,
        length: Optional[int] = None
    ) -> str:
        """Map Oracle type to PostgreSQL type.
        
        Args:
            oracle_type: Oracle data type
            precision: Numeric precision
            scale: Numeric scale
            length: Character length
            
        Returns:
            PostgreSQL data type
        """
        # Normalize type name
        oracle_type = oracle_type.upper().strip()
        
        # Handle NUMBER with precision/scale
        if oracle_type == "NUMBER":
            if precision is not None and scale is not None:
                if scale == 0:
                    # Integer type
                    if precision <= 4:
                        return "SMALLINT"
                    elif precision <= 9:
                        return "INTEGER"
                    else:
                        return "BIGINT"
                else:
                    # Decimal type
                    return f"NUMERIC({precision},{scale})"
            elif precision is not None:
                return f"NUMERIC({precision})"
            else:
                return "NUMERIC"
        
        # Handle VARCHAR2/CHAR with length
        if oracle_type in ("VARCHAR2", "NVARCHAR2") and length:
            return f"VARCHAR({length})"
        
        if oracle_type in ("CHAR", "NCHAR") and length:
            return f"CHAR({length})"
        
        # Use mapping table
        pg_type = cls.TYPE_MAP.get(oracle_type)
        
        if pg_type:
            return pg_type
        
        # Default to TEXT if unknown
        return "TEXT"
    
    @classmethod
    def get_all_mappings(cls) -> Dict[str, str]:
        """Get all type mappings.
        
        Returns:
            Dictionary of Oracle to PostgreSQL type mappings
        """
        return cls.TYPE_MAP.copy()
