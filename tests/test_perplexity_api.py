#!/usr/bin/env python3
"""
Simple test to verify the Perplexity API client works
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from perplexity_app import PerplexityAPI

async def test_api():
    """Test the Perplexity API client"""
    try:
        api_client = PerplexityAPI()
        print("✅ API client initialized successfully")
        
        # Test with a simple query
        response = await api_client.call_api("What is the capital of France?", model="sonar-small-chat")
        
        print("✅ API call successful!")
        print(f"Model used: {response.get('model')}")
        
        choices = response.get("choices", [])
        if choices:
            content = choices[0].get("message", {}).get("content", "No content")
            print(f"Response: {content[:200]}...")  # Print first 200 chars
        
        return True
        
    except ValueError as e:
        print(f"⚠️  Configuration issue: {e}")
        print("Make sure you have set your PERPLEXITY_API_KEY in the .env file")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Perplexity API client...")
    success = asyncio.run(test_api())
    
    if success:
        print("\n🎉 API test passed!")
    else:
        print("\n💥 API test failed!")