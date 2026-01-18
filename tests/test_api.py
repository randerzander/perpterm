#!/usr/bin/env python3
"""
Simple test to verify the Perplexity API is working
"""

import asyncio
from perplexity_app import PerplexityAPI

async def test_api():
    api = PerplexityAPI()
    try:
        response = await api.call_api("What is the capital of France?")
        print("API Response received:")
        print(response)
        return True
    except Exception as e:
        print(f"API Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Perplexity API connection...")
    success = asyncio.run(test_api())
    if success:
        print("API test successful!")
    else:
        print("API test failed!")