#!/usr/bin/env python3
"""
OpenAI Configuration Helper
Easy setup for OpenAI API key integration
"""

import os
import sys
from pathlib import Path

def setup_openai_key():
    """Interactive setup for OpenAI API key"""
    print("\n" + "="*80)
    print("🔑 OpenAI API Key Configuration")
    print("="*80)
    
    print("\n📝 This will help you configure OpenAI for:")
    print("   - Better embeddings (text-embedding-3-small or ada-002)")
    print("   - Real LLM responses (GPT-4, GPT-3.5-turbo)")
    print("   - Natural language to SQL")
    print("   - Enhanced retrieval\n")
    
    # Check if key already set
    existing_key = os.environ.get('OPENAI_API_KEY', '')
    if existing_key:
        print(f"✅ OpenAI API key is already set!")
        print(f"   Key: {existing_key[:8]}...{existing_key[-4:]}")
        
        change = input("\n   Change it? (y/n): ").strip().lower()
        if change != 'y':
            print("\n✅ Keeping existing key")
            return existing_key
    
    # Get API key
    print("\n📌 Enter your OpenAI API key:")
    print("   (Get it from: https://platform.openai.com/api-keys)")
    api_key = input("\n   API Key: ").strip()
    
    if not api_key:
        print("\n❌ No API key provided")
        return None
    
    if not api_key.startswith('sk-'):
        print("\n⚠️  Warning: OpenAI keys usually start with 'sk-'")
        confirm = input("   Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            return None
    
    # Set environment variable
    os.environ['OPENAI_API_KEY'] = api_key
    
    # Save to config file
    config_file = Path(__file__).parent / '.openai_config'
    try:
        with open(config_file, 'w') as f:
            f.write(f"OPENAI_API_KEY={api_key}\n")
        print(f"\n✅ API key saved to: {config_file}")
    except Exception as e:
        print(f"\n⚠️  Could not save to file: {e}")
    
    print("\n✅ OpenAI API key configured!")
    print(f"   Key: {api_key[:8]}...{api_key[-4:]}")
    
    return api_key


def load_openai_key():
    """Load OpenAI API key from environment or config file"""
    # Check environment variable first
    api_key = os.environ.get('OPENAI_API_KEY')
    if api_key:
        return api_key
    
    # Try to load from config file
    config_file = Path(__file__).parent / '.openai_config'
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                for line in f:
                    if line.startswith('OPENAI_API_KEY='):
                        api_key = line.split('=', 1)[1].strip()
                        os.environ['OPENAI_API_KEY'] = api_key
                        return api_key
        except Exception as e:
            print(f"⚠️  Error reading config: {e}")
    
    return None


def is_openai_available():
    """Check if OpenAI library is available and importable"""
    try:
        import openai
        from openai import OpenAI
        return True
    except ImportError:
        return False
    except Exception:
        return False


def test_openai_connection(api_key=None):
    """Test OpenAI API connection"""
    print("\n" + "="*80)
    print("🧪 Testing OpenAI Connection")
    print("="*80 + "\n")
    
    if not api_key:
        api_key = load_openai_key()
    
    if not api_key:
        print("❌ No API key found")
        return False
    
    try:
        import openai
        print("✅ OpenAI library installed")
    except ImportError:
        print("❌ OpenAI library not installed")
        print("\n   Install with: pip install openai")
        return False
    except Exception as e:
        print(f"❌ OpenAI library import error: {e}")
        print("\n   This might be due to version compatibility issues.")
        print("   Try: pip install --upgrade openai pydantic pydantic-core")
        return False
    
    # Test API key
    print(f"🔑 Testing key: {api_key[:8]}...{api_key[-4:]}")
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        # Test with a simple embedding
        print("📊 Testing embeddings...")
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input="test"
        )
        
        print(f"✅ Success! Embedding dimension: {len(response.data[0].embedding)}")
        print(f"   Model: {response.model}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Possible solutions:")
        print("   1. Check your API key is valid")
        print("   2. Ensure you have OpenAI credits")
        print("   3. Try: pip install --upgrade openai")
        return False


def show_usage_examples():
    """Show examples of how to use OpenAI in RAG systems"""
    print("\n" + "="*80)
    print("📚 Usage Examples")
    print("="*80)
    
    print("\n1️⃣  Vector RAG Memory with OpenAI Embeddings:")
    print("-" * 80)
    print("""
from src.memory.vector_rag import VectorRAGMemory

memory = VectorRAGMemory(
    embedder_type='openai',              # Use OpenAI embeddings
    embedder_kwargs={
        'api_key': 'your-key',           # Or auto-loaded from config
        'model': 'text-embedding-ada-002'  # Or text-embedding-3-small
    },
    llm_provider='openai',               # Use OpenAI for LLM
    llm_kwargs={
        'api_key': 'your-key',
        'model': 'gpt-3.5-turbo'         # Or gpt-4
    }
)
""")
    
    print("\n2️⃣  Structured RAG Memory with OpenAI LLM:")
    print("-" * 80)
    print("""
from src.memory.structured_rag import StructuredRAGMemory

memory = StructuredRAGMemory(
    llm_provider='openai',
    llm_kwargs={
        'api_key': 'your-key',
        'model': 'gpt-3.5-turbo'
    }
)
""")
    
    print("\n3️⃣  Reflective RAG Memory (Full OpenAI):")
    print("-" * 80)
    print("""
from src.memory.reflective_rag import ReflectiveRAGMemory

memory = ReflectiveRAGMemory(
    embedder_type='openai',
    embedder_kwargs={'api_key': 'your-key'},
    llm_provider='openai',
    llm_kwargs={'api_key': 'your-key'}
)
""")
    
    print("\n4️⃣  Using Comparison Tool with OpenAI:")
    print("-" * 80)
    print("""
# Just run with OpenAI configured:
python compare_rag_systems.py

# Or modify compare_rag_systems.py to use:
self.vector_memory = VectorRAGMemory(
    embedder_type='openai',
    llm_provider='openai'
)
""")
    
    print("\n5️⃣  Auto-load API key from config:")
    print("-" * 80)
    print("""
from config_openai import load_openai_key

api_key = load_openai_key()  # Auto-loads from environment or .openai_config

memory = VectorRAGMemory(
    embedder_type='openai',
    embedder_kwargs={'api_key': api_key}
)
""")


def main():
    """Main entry point"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                     🔑 OpenAI Configuration Helper                           ║
║                                                                              ║
║                    Configure OpenAI API for RAG Systems                      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    print("\nWhat would you like to do?")
    print("  1. Setup OpenAI API key")
    print("  2. Test OpenAI connection")
    print("  3. Show usage examples")
    print("  4. All of the above")
    print("  5. Exit")
    
    while True:
        choice = input("\nYour choice (1-5): ").strip()
        if choice in ['1', '2', '3', '4', '5']:
            break
        print("❌ Invalid choice. Please enter 1-5")
    
    if choice == '5':
        print("\n👋 Goodbye!")
        return
    
    api_key = None
    
    if choice in ['1', '4']:
        api_key = setup_openai_key()
    
    if choice in ['2', '4']:
        if not api_key:
            api_key = load_openai_key()
        test_openai_connection(api_key)
    
    if choice in ['3', '4']:
        show_usage_examples()
    
    print("\n" + "="*80)
    print("✅ Configuration Complete!")
    print("="*80)
    print("\n📝 Next steps:")
    print("   1. Your API key is ready to use")
    print("   2. Update your scripts to use OpenAI")
    print("   3. Run demos or comparison tool")
    print("\n💡 Tip: The API key is auto-loaded from .openai_config")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

