#!/usr/bin/env python3
"""
Test script to try the 'sonar' model specifically
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

def test_sonar_model():
    """Test with the 'sonar' model specifically"""
    
    # Get API key from environment variable
    api_key = os.getenv("PERPLEXITY_API_KEY") or os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ Error: PERPLEXITY_API_KEY or OPENAI_API_KEY environment variable not set")
        print("Please set your API key:")
        print("export PERPLEXITY_API_KEY='your-perplexity-api-key'")
        return False
    
    url = "https://api.perplexity.ai/chat/completions"
    
    # Try the 'sonar' model specifically
    payload = {
        "model": "sonar",  # The model you suggested
        "messages": [
            {"role": "user", "content": "What is the capital of France?"}
        ],
        "max_tokens": 100,
        "temperature": 0.7
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    print("📡 Testing Perplexity API with model: 'sonar'")
    print(f"Query: {payload['messages'][0]['content']}")
    print("-" * 60)
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! API Response received successfully!")
            print(f"Status Code: {response.status_code}")
            print(f"Model used: {result.get('model', 'Unknown')}")
            print(f"Usage: {result.get('usage', 'N/A')}")
            print("\n💬 Response:")
            choice = result.get('choices', [{}])[0]
            message = choice.get('message', {})
            print(message.get('content', 'No content'))
            print("-" * 60)
            return True
        elif response.status_code == 400:
            print(f"❌ Invalid model: {payload['model']}")
            print(f"Response: {response.text}")
            return False
        elif response.status_code == 401:
            print(f"❌ Unauthorized: Check your API key")
            return False
        elif response.status_code == 429:
            print(f"❌ Rate limited: Try again later")
            return False
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing 'sonar' Model")
    print("=" * 40)
    
    success = test_sonar_model()
    
    if success:
        print("\n🎉 'sonar' model test completed successfully!")
    else:
        print("\n💥 'sonar' model test failed!")
        print("\n💡 The 'sonar' model might not be available in your account tier.")
        print("   Try other sonar variants like 'sonar-small-chat' or 'sonar-small-online'.")