"""
LLM Auto-Detection and Configuration

Automatically detects available LLM providers and configures the system
to use real LLM responses when possible, falling back to mock when needed.
"""

import os
import sys
from typing import Optional, Dict, Any, Tuple
from pathlib import Path


def is_openai_available() -> bool:
    """Check if OpenAI library is available"""
    try:
        import openai
        from openai import OpenAI
        return True
    except ImportError:
        return False
    except Exception:
        return False


def load_openai_key() -> Optional[str]:
    """Load OpenAI API key from various sources"""
    # 1. Environment variable
    api_key = os.environ.get('OPENAI_API_KEY')
    if api_key and api_key != 'your_openai_api_key_here':
        return api_key
    
    # 2. Load from .env file (priority)
    project_root = Path(__file__).parent.parent.parent
    env_file = project_root / '.env'
    if env_file.exists():
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('OPENAI_API_KEY=') and not line.startswith('#'):
                        api_key = line.split('=', 1)[1].strip().strip('"\'')
                        if api_key and api_key != 'your_openai_api_key_here':
                            os.environ['OPENAI_API_KEY'] = api_key
                            return api_key
        except Exception:
            pass
    
    # 3. Config file in project root
    config_file = project_root / '.openai_config'
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('OPENAI_API_KEY=') and not line.startswith('#'):
                        api_key = line.split('=', 1)[1].strip().strip('"\'')
                        if api_key and api_key != 'your_openai_api_key_here':
                            os.environ['OPENAI_API_KEY'] = api_key
                            return api_key
        except Exception:
            pass
    
    return None


def test_openai_connection(api_key: str) -> bool:
    """Test if OpenAI API key works"""
    if not is_openai_available():
        return False
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        # Test with a simple embedding (cheapest operation)
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input="test"
        )
        return True
    except Exception:
        return False


def get_optimal_llm_config() -> Tuple[str, Dict[str, Any], Dict[str, Any]]:
    """
    Get optimal LLM configuration based on available resources
    
    Returns:
        Tuple of (llm_provider, llm_kwargs, embedder_kwargs)
    """
    # Load API key first
    api_key = load_openai_key()
    
    if api_key:
        # Assume OpenAI is available if we have a key
        return (
            'openai',
            {'api_key': api_key, 'model': 'gpt-3.5-turbo'},
            {'api_key': api_key, 'model': 'text-embedding-ada-002'}
        )
    
    # Fallback to mock only if no key found
    return (
        'mock',
        {},
        {}
    )


def setup_openai_key_interactive() -> Optional[str]:
    """Interactive setup for OpenAI API key"""
    print("\n" + "="*60)
    print("🔑 OpenAI API Key Setup")
    print("="*60)
    
    print("\n📝 To use real LLM responses, you need an OpenAI API key")
    print("   Get one at: https://platform.openai.com/api-keys")
    
    api_key = input("\n🔑 Enter your OpenAI API key (or press Enter to skip): ").strip()
    
    if not api_key:
        print("⏭️  Skipping OpenAI setup - will use mock LLM")
        return None
    
    if not api_key.startswith('sk-'):
        print("⚠️  Warning: OpenAI keys usually start with 'sk-'")
        confirm = input("   Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            return None
    
    # Test the key
    print("🧪 Testing API key...")
    if test_openai_connection(api_key):
        print("✅ API key works!")
        
        # Save to config file
        config_file = Path(__file__).parent.parent.parent / '.openai_config'
        try:
            with open(config_file, 'w') as f:
                f.write(f"OPENAI_API_KEY={api_key}\n")
            print(f"💾 Saved to: {config_file}")
        except Exception as e:
            print(f"⚠️  Could not save config: {e}")
        
        # Set for current session
        os.environ['OPENAI_API_KEY'] = api_key
        return api_key
    else:
        print("❌ API key test failed")
        print("   Please check your key and try again")
        return None


def auto_configure_llm(interactive: bool = True) -> Tuple[str, Dict[str, Any], Dict[str, Any]]:
    """
    Auto-configure LLM with optional interactive setup
    
    Args:
        interactive: If True, prompt user for API key if not found
        
    Returns:
        Tuple of (llm_provider, llm_kwargs, embedder_kwargs)
    """
    # First try to get existing configuration
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    
    # If we got mock and interactive mode is enabled, try setup
    if llm_provider == 'mock' and interactive:
        print("\n💡 Would you like to set up OpenAI for better results?")
        choice = input("   Setup OpenAI now? (y/n): ").strip().lower()
        
        if choice == 'y':
            api_key = setup_openai_key_interactive()
            if api_key:
                return (
                    'openai',
                    {'api_key': api_key, 'model': 'gpt-3.5-turbo'},
                    {'api_key': api_key, 'model': 'text-embedding-ada-002'}
                )
    
    return llm_provider, llm_kwargs, embedder_kwargs


def print_llm_status():
    """Print current LLM configuration status"""
    # Check OpenAI library
    openai_lib = is_openai_available()
    
    # Check API key
    api_key = load_openai_key()
    if api_key and openai_lib:
        if test_openai_connection(api_key):
            print("✅ OpenAI configured and ready")
        else:
            print("⚠️  OpenAI key found but connection failed")
    else:
        print("⚠️  OpenAI not configured - using fallback")


if __name__ == "__main__":
    print_llm_status()
    
    print("\n🔧 Testing auto-configuration...")
    llm_provider, llm_kwargs, embedder_kwargs = auto_configure_llm(interactive=True)
    
    print(f"\n📋 Final Configuration:")
    print(f"   LLM Provider: {llm_provider}")
    print(f"   LLM Model: {llm_kwargs.get('model', 'N/A')}")
    print(f"   Embedder Model: {embedder_kwargs.get('model', 'N/A')}")
