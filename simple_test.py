#!/usr/bin/env python3
"""
Simple test for search functionality
"""

import time
import requests

def test_basic_endpoints():
    """Test basic API endpoints"""
    print("🚀 Testing Basic Endpoints")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    # Wait for server
    print("⏳ Waiting for server...")
    time.sleep(2)
    
    # Test health
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health endpoint working")
            data = response.json()
            print(f"   Status: {data.get('status')}")
            print(f"   Embeddings: {data.get('embeddings')}")
        else:
            print(f"❌ Health failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health error: {e}")
    
    # Test statistics
    try:
        response = requests.get(f"{base_url}/statistics", timeout=5)
        if response.status_code == 200:
            print("✅ Statistics endpoint working")
            data = response.json()
            print(f"   Total notes: {data.get('total_notes', 0)}")
            print(f"   Vector size: {data.get('vector_size', 0)}")
        else:
            print(f"❌ Statistics failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Statistics error: {e}")
    
    # Test search API
    try:
        response = requests.get(f"{base_url}/api/search", params={
            "q": "test",
            "limit": 3,
            "threshold": 0.1
        }, timeout=5)
        if response.status_code == 200:
            print("✅ Search API working")
            data = response.json()
            print(f"   Results: {len(data.get('results', []))}")
        else:
            print(f"❌ Search API failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Search API error: {e}")
    
    # Test web pages
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Home page working")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Home page error: {e}")
    
    try:
        response = requests.get(f"{base_url}/search", timeout=5)
        if response.status_code == 200:
            print("✅ Search page working")
        else:
            print(f"❌ Search page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Search page error: {e}")

if __name__ == "__main__":
    test_basic_endpoints() 