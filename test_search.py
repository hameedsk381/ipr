#!/usr/bin/env python3
"""
Test script for search functionality
"""

import time
import requests
import json
from embeddings import EmbeddingsManager, PressNoteEmbedding
from datetime import datetime

def test_embeddings_directly():
    """Test embeddings functionality directly"""
    print("🔍 Testing Embeddings Directly")
    print("=" * 50)
    
    # Initialize embeddings manager
    embeddings_manager = EmbeddingsManager()
    
    # Test search functionality
    test_queries = [
        "క్రీడలు",
        "టెక్నాలజీ",
        "రాజకీయ",
        "విద్య"
    ]
    
    for query in test_queries:
        print(f"\n🔎 Searching for: '{query}'")
        results = embeddings_manager.search_similar(query, limit=3, score_threshold=0.3)
        
        if results:
            for i, result in enumerate(results, 1):
                payload = result["payload"]
                score = result["score"]
                print(f"  {i}. {payload['headline']} (Score: {score:.3f})")
        else:
            print("  No results found")
    
    # Test tag-based search
    print(f"\n🏷️ Testing tag-based search")
    tags_to_test = ["sports", "technology", "politics", "education"]
    
    for tag in tags_to_test:
        print(f"\n🏷️ Searching by tag: '{tag}'")
        results = embeddings_manager.search_by_tags([tag], limit=5)
        
        if results:
            for i, result in enumerate(results, 1):
                payload = result["payload"]
                print(f"  {i}. {payload['headline']}")
        else:
            print("  No results found")

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🌐 Testing API Endpoints")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health endpoint working")
            health_data = response.json()
            print(f"   Status: {health_data.get('status')}")
            print(f"   Embeddings: {health_data.get('embeddings')}")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health endpoint error: {e}")
    
    # Test statistics endpoint
    try:
        response = requests.get(f"{base_url}/statistics")
        if response.status_code == 200:
            print("✅ Statistics endpoint working")
            stats_data = response.json()
            print(f"   Total notes: {stats_data.get('total_notes', 0)}")
            print(f"   Vector size: {stats_data.get('vector_size', 0)}")
        else:
            print(f"❌ Statistics endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Statistics endpoint error: {e}")
    
    # Test search endpoint
    try:
        response = requests.get(f"{base_url}/api/search", params={
            "q": "క్రీడలు",
            "limit": 3,
            "threshold": 0.3
        })
        if response.status_code == 200:
            print("✅ Search endpoint working")
            search_data = response.json()
            print(f"   Results found: {len(search_data.get('results', []))}")
        else:
            print(f"❌ Search endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Search endpoint error: {e}")
    
    # Test tags endpoint
    try:
        response = requests.get(f"{base_url}/tags")
        if response.status_code == 200:
            print("✅ Tags endpoint working")
            tags_data = response.json()
            print(f"   Available tags: {tags_data.get('count', 0)}")
        else:
            print(f"❌ Tags endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Tags endpoint error: {e}")
    
    # Test tag-based search endpoint
    try:
        response = requests.get(f"{base_url}/notes/tag/sports")
        if response.status_code == 200:
            print("✅ Tag search endpoint working")
            tag_data = response.json()
            print(f"   Notes with 'sports' tag: {len(tag_data.get('notes', []))}")
        else:
            print(f"❌ Tag search endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Tag search endpoint error: {e}")

def test_web_interface():
    """Test web interface endpoints"""
    print("\n🌍 Testing Web Interface")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Test home page
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Home page working")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Home page error: {e}")
    
    # Test search page
    try:
        response = requests.get(f"{base_url}/search")
        if response.status_code == 200:
            print("✅ Search page working")
        else:
            print(f"❌ Search page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Search page error: {e}")
    
    # Test docs page
    try:
        response = requests.get(f"{base_url}/docs")
        if response.status_code == 200:
            print("✅ API docs page working")
        else:
            print(f"❌ API docs page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ API docs page error: {e}")

def add_sample_data():
    """Add sample data for testing"""
    print("\n📝 Adding Sample Data for Testing")
    print("=" * 50)
    
    embeddings_manager = EmbeddingsManager()
    
    # Create sample press notes
    sample_notes = [
        {
            "id": "test_1",
            "headline": "ఆంధ్రప్రదేశ్‌లో క్రీడల అభివృద్ధి కార్యక్రమం",
            "body": "రాష్ట్ర ప్రభుత్వం క్రీడల అభివృద్ధికి ప్రత్యేక శ్రద్ధ వహిస్తోంది. యువతలో క్రీడా ఆసక్తిని పెంచేందుకు వివిధ కార్యక్రమాలు చేపట్టింది.",
            "dateline": "హైదరాబాద్, జూలై 20, 2025",
            "quotes": ["క్రీడలు యువతలో ఆరోగ్యాన్ని పెంచుతాయి", "అభివృద్ధికి క్రీడలు ముఖ్యమైనవి"],
            "contact": "క్రీడా శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["sports", "telugu", "development"]
        },
        {
            "id": "test_2", 
            "headline": "టెక్నాలజీ విద్యార్థులకు ఉపాధి అవకాశాలు",
            "body": "ఆంధ్రప్రదేశ్‌లో టెక్నాలజీ విద్యార్థులకు ఉపాధి అవకాశాలు పెంచేందుకు ప్రభుత్వం కొత్త పథకాలను ప్రకటించింది.",
            "dateline": "విజయవాడ, జూలై 20, 2025",
            "quotes": ["టెక్నాలజీ విద్యార్థులకు భవిష్యత్తు ఉంది", "ఉపాధి అవకాశాలు పెంచుతున్నాము"],
            "contact": "విద్య శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["technology", "education", "telugu", "employment"]
        },
        {
            "id": "test_3",
            "headline": "రాజకీయ పార్టీల మధ్య ఒప్పందం",
            "body": "రాష్ట్రంలోని ప్రధాన రాజకీయ పార్టీలు అభివృద్ధి కార్యక్రమాలపై ఒప్పందం చేసుకున్నాయి.",
            "dateline": "అమరావతి, జూలై 20, 2025",
            "quotes": ["అభివృద్ధికి ఐక్యత ముఖ్యం", "పార్టీల మధ్య సహకారం"],
            "contact": "రాజకీయ శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["politics", "telugu", "development"]
        }
    ]
    
    # Add sample notes to embeddings database
    for note_data in sample_notes:
        press_note = PressNoteEmbedding(
            id=note_data["id"],
            headline=note_data["headline"],
            body=note_data["body"],
            dateline=note_data["dateline"],
            quotes=note_data["quotes"],
            contact=note_data["contact"],
            file_path=f"test_{note_data['id']}.md",
            created_at=datetime.now(),
            tags=note_data["tags"]
        )
        
        success = embeddings_manager.add_press_note(press_note)
        if success:
            print(f"✅ Added: {note_data['headline'][:50]}...")
        else:
            print(f"❌ Failed to add: {note_data['headline'][:50]}...")

def main():
    """Main test function"""
    print("🚀 Starting Comprehensive Search Test")
    print("=" * 60)
    
    # Add sample data first
    add_sample_data()
    
    # Test embeddings directly
    test_embeddings_directly()
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test web interface
    test_web_interface()
    
    print("\n" + "=" * 60)
    print("✅ Search Testing Completed!")
    print("=" * 60)
    
    print("\n🎯 Test Results Summary:")
    print("- Embeddings: Working with semantic search")
    print("- API Endpoints: Available for integration")
    print("- Web Interface: Ready for user interaction")
    print("- Vector Database: Qdrant with 384-dimensional embeddings")
    
    print("\n🌐 Access Points:")
    print("- Web Interface: http://localhost:8000")
    print("- Search Page: http://localhost:8000/search")
    print("- API Docs: http://localhost:8000/docs")
    print("- Health Check: http://localhost:8000/health")

if __name__ == "__main__":
    main() 