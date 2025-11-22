"""
Data Parsers for Multiple Formats
Handles PDF, HTML, SQL, CSV, and Database sources
"""

import json
import csv
from typing import List, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass


@dataclass
class Document:
    """Represents a parsed document"""
    content: str
    metadata: Dict[str, Any]
    source: str
    doc_type: str


class PDFParser:
    """Parse PDF documents"""
    
    def __init__(self):
        try:
            import PyPDF2
            self.PyPDF2 = PyPDF2
        except ImportError:
            raise ImportError("Install PyPDF2: pip install PyPDF2")
    
    def parse(self, file_path: str) -> List[Document]:
        """Parse PDF and extract text"""
        documents = []
        with open(file_path, 'rb') as file:
            pdf_reader = self.PyPDF2.PdfReader(file)
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                if text.strip():
                    doc = Document(
                        content=text,
                        metadata={
                            'page': page_num + 1,
                            'total_pages': len(pdf_reader.pages)
                        },
                        source=file_path,
                        doc_type='pdf'
                    )
                    documents.append(doc)
        return documents


class HTMLParser:
    """Parse HTML documents"""
    
    def __init__(self):
        try:
            from bs4 import BeautifulSoup
            self.BeautifulSoup = BeautifulSoup
        except ImportError:
            raise ImportError("Install beautifulsoup4: pip install beautifulsoup4 lxml")
    
    def parse(self, file_path: str) -> List[Document]:
        """Parse HTML and extract text"""
        with open(file_path, 'r', encoding='utf-8') as file:
            html_content = file.read()
        
        soup = self.BeautifulSoup(html_content, 'lxml')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Extract text
        text = soup.get_text(separator=' ', strip=True)
        
        # Extract metadata
        title = soup.find('title')
        title_text = title.string if title else "No title"
        
        doc = Document(
            content=text,
            metadata={
                'title': title_text,
                'url': file_path
            },
            source=file_path,
            doc_type='html'
        )
        return [doc]


class SQLParser:
    """Parse SQL dump files"""
    
    def parse(self, file_path: str) -> List[Document]:
        """Parse SQL file and extract schema/data information"""
        with open(file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()
        
        # Split by common SQL statements
        statements = []
        current_statement = []
        
        for line in sql_content.split('\n'):
            line = line.strip()
            if line and not line.startswith('--'):
                current_statement.append(line)
                if line.endswith(';'):
                    statements.append(' '.join(current_statement))
                    current_statement = []
        
        documents = []
        for idx, statement in enumerate(statements):
            if statement.strip():
                doc = Document(
                    content=statement,
                    metadata={
                        'statement_number': idx + 1,
                        'total_statements': len(statements)
                    },
                    source=file_path,
                    doc_type='sql'
                )
                documents.append(doc)
        
        return documents


class CSVParser:
    """Parse CSV files"""
    
    def parse(self, file_path: str, text_columns: Optional[List[str]] = None) -> List[Document]:
        """Parse CSV and convert rows to documents"""
        documents = []
        
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for idx, row in enumerate(reader):
                # If specific columns are specified, use only those
                if text_columns:
                    content = ' '.join(str(row.get(col, '')) for col in text_columns)
                else:
                    # Use all columns
                    content = ' '.join(f"{k}: {v}" for k, v in row.items())
                
                doc = Document(
                    content=content,
                    metadata={
                        'row_number': idx + 1,
                        **row
                    },
                    source=file_path,
                    doc_type='csv'
                )
                documents.append(doc)
        
        return documents


class JSONParser:
    """Parse JSON files"""
    
    def parse(self, file_path: str, content_key: Optional[str] = None) -> List[Document]:
        """Parse JSON file"""
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        documents = []
        
        # Handle different JSON structures
        if isinstance(data, list):
            for idx, item in enumerate(data):
                content = self._extract_content(item, content_key)
                doc = Document(
                    content=content,
                    metadata={
                        'index': idx,
                        'total_items': len(data)
                    },
                    source=file_path,
                    doc_type='json'
                )
                documents.append(doc)
        elif isinstance(data, dict):
            content = self._extract_content(data, content_key)
            doc = Document(
                content=content,
                metadata={'type': 'single_object'},
                source=file_path,
                doc_type='json'
            )
            documents.append(doc)
        
        return documents
    
    def _extract_content(self, item: Any, content_key: Optional[str]) -> str:
        """Extract content from JSON item"""
        if content_key and isinstance(item, dict):
            return str(item.get(content_key, ''))
        return json.dumps(item, indent=2)


class DatabaseParser:
    """Parse data from databases"""
    
    def __init__(self):
        try:
            import sqlalchemy
            self.sqlalchemy = sqlalchemy
        except ImportError:
            raise ImportError("Install sqlalchemy: pip install sqlalchemy")
    
    def parse(self, connection_string: str, table_name: str, 
              text_columns: Optional[List[str]] = None) -> List[Document]:
        """Parse table from database"""
        engine = self.sqlalchemy.create_engine(connection_string)
        
        query = f"SELECT * FROM {table_name}"
        
        documents = []
        with engine.connect() as connection:
            result = connection.execute(self.sqlalchemy.text(query))
            
            for idx, row in enumerate(result):
                row_dict = dict(row._mapping)
                
                # Create content from specified columns or all columns
                if text_columns:
                    content = ' '.join(str(row_dict.get(col, '')) for col in text_columns)
                else:
                    content = ' '.join(f"{k}: {v}" for k, v in row_dict.items())
                
                doc = Document(
                    content=content,
                    metadata={
                        'table': table_name,
                        'row_number': idx + 1,
                        **row_dict
                    },
                    source=f"{connection_string}/{table_name}",
                    doc_type='database'
                )
                documents.append(doc)
        
        return documents


class UniversalParser:
    """Universal parser that routes to specific parsers based on file type"""
    
    def __init__(self):
        # Lazy-load parsers - only create them when needed
        self._parsers = {}
    
    def _get_parser(self, extension: str):
        """Get or create parser for file type (lazy loading)"""
        if extension not in self._parsers:
            if extension == '.pdf':
                self._parsers[extension] = PDFParser()
            elif extension in ['.html', '.htm']:
                self._parsers[extension] = HTMLParser()
            elif extension == '.sql':
                self._parsers[extension] = SQLParser()
            elif extension == '.csv':
                self._parsers[extension] = CSVParser()
            elif extension == '.json':
                self._parsers[extension] = JSONParser()
            else:
                raise ValueError(f"Unsupported file type: {extension}")
        
        return self._parsers[extension]
    
    def parse(self, file_path: str, **kwargs) -> List[Document]:
        """Parse file based on extension"""
        path = Path(file_path)
        extension = path.suffix.lower()
        
        parser = self._get_parser(extension)
        return parser.parse(file_path, **kwargs)
    
    def parse_database(self, connection_string: str, table_name: str, **kwargs) -> List[Document]:
        """Parse database table"""
        db_parser = DatabaseParser()
        return db_parser.parse(connection_string, table_name, **kwargs)


# Example usage
if __name__ == "__main__":
    # Example of parsing different formats
    parser = UniversalParser()
    
    # Parse PDF
    # docs = parser.parse("example.pdf")
    
    # Parse HTML
    # docs = parser.parse("example.html")
    
    # Parse CSV
    # docs = parser.parse("courses.csv", text_columns=["name", "description"])
    
    # Parse Database
    # docs = parser.parse_database("sqlite:///courses.db", "courses", text_columns=["name", "description"])
    
    print("Parser initialized successfully!")

