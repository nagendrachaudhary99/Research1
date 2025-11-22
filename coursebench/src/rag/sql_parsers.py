"""
SQL-based Data Parsers for Structured Memory
Handles conversion of various formats to SQL database
"""

import sqlite3
import json
import csv
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SQLSchemaManager:
    """Manages SQL schema creation and modification"""
    
    def __init__(self, connection):
        self.conn = connection
        self.cursor = self.conn.cursor()
    
    def create_courses_schema(self):
        """Create standard courses schema"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id TEXT PRIMARY KEY,
                name TEXT,
                dept TEXT,
                number INTEGER,
                credits INTEGER,
                timeslot TEXT,
                description TEXT
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS prereqs (
                course_id TEXT,
                req_id TEXT,
                FOREIGN KEY (course_id) REFERENCES courses(id)
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS taken (
                course_id TEXT,
                FOREIGN KEY (course_id) REFERENCES courses(id)
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS current_plan (
                course_id TEXT,
                FOREIGN KEY (course_id) REFERENCES courses(id)
            )
        """)
        
        # Create indexes for faster queries
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_courses_dept ON courses(dept)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_courses_name ON courses(name)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_prereqs_course ON prereqs(course_id)")
        
        self.conn.commit()
        logger.info("Created courses schema")
    
    def create_table_from_dict(self, table_name: str, columns: Dict[str, str]):
        """
        Create table from column definitions
        
        Args:
            table_name: Name of the table
            columns: Dict of {column_name: sql_type}
        """
        column_defs = ", ".join([f"{col} {dtype}" for col, dtype in columns.items()])
        self.cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({column_defs})")
        self.conn.commit()
        logger.info(f"Created table: {table_name}")
    
    def get_tables(self) -> List[str]:
        """Get list of tables in database"""
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in self.cursor.fetchall()]
    
    def get_columns(self, table_name: str) -> List[str]:
        """Get columns of a table"""
        self.cursor.execute(f"PRAGMA table_info({table_name})")
        return [row[1] for row in self.cursor.fetchall()]


class SQLDataLoader:
    """Loads data from various formats into SQL database"""
    
    def __init__(self, connection):
        self.conn = connection
        self.cursor = self.conn.cursor()
        self.schema_manager = SQLSchemaManager(connection)
    
    def load_courses_from_objects(self, catalog: List[Any], profile: Any):
        """Load courses from Course objects (standard CourseBench format)"""
        logger.info(f"Loading {len(catalog)} courses from objects")
        
        # Create schema
        self.schema_manager.create_courses_schema()
        
        # Insert courses
        for course in catalog:
            self.cursor.execute("""
                INSERT OR REPLACE INTO courses (id, name, dept, number, credits, timeslot, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (course.id, course.name, course.dept, course.number, 
                  course.credits, course.timeslot, course.name))
            
            # Insert prerequisites
            for prereq in course.prereqs:
                self.cursor.execute("""
                    INSERT INTO prereqs (course_id, req_id) VALUES (?, ?)
                """, (course.id, prereq))
        
        # Insert taken courses
        for course_id in profile.taken:
            self.cursor.execute("INSERT INTO taken (course_id) VALUES (?)", (course_id,))
        
        self.conn.commit()
        logger.info("Loaded courses into database")
    
    def load_csv(self, file_path: str, table_name: str, 
                 column_mapping: Optional[Dict[str, str]] = None):
        """
        Load CSV file into SQL table
        
        Args:
            file_path: Path to CSV file
            table_name: Name of table to create
            column_mapping: Optional mapping of CSV columns to SQL types
        """
        logger.info(f"Loading CSV from {file_path} into table {table_name}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            
            # Create table if column mapping provided
            if column_mapping:
                self.schema_manager.create_table_from_dict(table_name, column_mapping)
            else:
                # Infer types (default to TEXT)
                column_mapping = {col: 'TEXT' for col in headers}
                self.schema_manager.create_table_from_dict(table_name, column_mapping)
            
            # Insert data
            for row in reader:
                placeholders = ', '.join(['?' for _ in headers])
                columns = ', '.join(headers)
                values = [row[col] for col in headers]
                
                self.cursor.execute(
                    f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})",
                    values
                )
        
        self.conn.commit()
        row_count = self.cursor.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        logger.info(f"Loaded {row_count} rows into {table_name}")
        return row_count
    
    def load_json(self, file_path: str, table_name: str):
        """
        Load JSON file into SQL table
        
        Args:
            file_path: Path to JSON file
            table_name: Name of table to create
        """
        logger.info(f"Loading JSON from {file_path} into table {table_name}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            data = [data]
        
        if not data:
            logger.warning("No data in JSON file")
            return 0
        
        # Infer schema from first item
        first_item = data[0]
        columns = {key: 'TEXT' for key in first_item.keys()}
        self.schema_manager.create_table_from_dict(table_name, columns)
        
        # Insert data
        for item in data:
            keys = list(item.keys())
            placeholders = ', '.join(['?' for _ in keys])
            columns_str = ', '.join(keys)
            values = [str(item[k]) for k in keys]
            
            self.cursor.execute(
                f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})",
                values
            )
        
        self.conn.commit()
        logger.info(f"Loaded {len(data)} items into {table_name}")
        return len(data)
    
    def load_sql_dump(self, file_path: str):
        """
        Load SQL dump file
        
        Args:
            file_path: Path to SQL file
        """
        logger.info(f"Loading SQL dump from {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Execute SQL script
        self.cursor.executescript(sql_script)
        self.conn.commit()
        
        tables = self.schema_manager.get_tables()
        logger.info(f"Loaded SQL dump. Tables: {tables}")
        return len(tables)
    
    def load_from_dict_list(self, data: List[Dict], table_name: str):
        """
        Load data from list of dictionaries
        
        Args:
            data: List of dictionaries
            table_name: Name of table to create
        """
        if not data:
            return 0
        
        # Infer schema
        first_item = data[0]
        columns = {key: 'TEXT' for key in first_item.keys()}
        self.schema_manager.create_table_from_dict(table_name, columns)
        
        # Insert data
        for item in data:
            keys = list(item.keys())
            placeholders = ', '.join(['?' for _ in keys])
            columns_str = ', '.join(keys)
            values = [str(item[k]) for k in keys]
            
            self.cursor.execute(
                f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})",
                values
            )
        
        self.conn.commit()
        return len(data)
    
    def execute_query(self, query: str) -> List[Tuple]:
        """Execute SQL query and return results"""
        self.cursor.execute(query)
        return self.cursor.fetchall()


class UniversalSQLParser:
    """Universal parser that loads data into SQL database"""
    
    def __init__(self, db_path: str = ":memory:"):
        """
        Initialize parser
        
        Args:
            db_path: Path to SQLite database (use ":memory:" for in-memory)
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.loader = SQLDataLoader(self.conn)
        self.schema_manager = SQLSchemaManager(self.conn)
    
    def load_file(self, file_path: str, table_name: Optional[str] = None, **kwargs) -> int:
        """
        Load file into database
        
        Args:
            file_path: Path to file
            table_name: Name of table (auto-generated if None)
            **kwargs: Additional arguments
            
        Returns:
            Number of rows loaded
        """
        path = Path(file_path)
        if table_name is None:
            table_name = path.stem
        
        extension = path.suffix.lower()
        
        if extension == '.csv':
            return self.loader.load_csv(file_path, table_name, **kwargs)
        elif extension == '.json':
            return self.loader.load_json(file_path, table_name)
        elif extension == '.sql':
            return self.loader.load_sql_dump(file_path)
        else:
            raise ValueError(f"Unsupported file type: {extension}")
    
    def get_connection(self):
        """Get database connection"""
        return self.conn
    
    def get_tables(self) -> List[str]:
        """Get list of tables"""
        return self.schema_manager.get_tables()
    
    def get_schema_info(self) -> Dict[str, List[str]]:
        """Get schema information for all tables"""
        tables = self.get_tables()
        schema_info = {}
        for table in tables:
            columns = self.schema_manager.get_columns(table)
            schema_info[table] = columns
        return schema_info
    
    def execute_query(self, query: str) -> List[Tuple]:
        """Execute query"""
        return self.loader.execute_query(query)


# Example usage
if __name__ == "__main__":
    print("Testing SQL Parsers...")
    
    # Create parser
    parser = UniversalSQLParser()
    
    # Create sample data
    sample_courses = [
        {"id": "CS101", "name": "Intro to Programming", "dept": "CS", 
         "number": "101", "credits": "3", "timeslot": "MWF-9"},
        {"id": "CS201", "name": "Data Structures", "dept": "CS", 
         "number": "201", "credits": "4", "timeslot": "TR-11"}
    ]
    
    # Load data
    parser.loader.load_from_dict_list(sample_courses, 'courses')
    
    # Get schema info
    print(f"Tables: {parser.get_tables()}")
    print(f"Schema: {parser.get_schema_info()}")
    
    # Query
    results = parser.execute_query("SELECT * FROM courses")
    print(f"Query results: {results}")
    
    print("✅ SQL parsers test successful!")

