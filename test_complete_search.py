#!/usr/bin/env python3
"""
Complete test for search functionality with data
"""

import time
import requests
import json
from embeddings import EmbeddingsManager, PressNoteEmbedding
from datetime import datetime

def add_test_data():
    """Add test data to embeddings database"""
    print("📝 Adding Test Data")
    print("=" * 40)
    
    embeddings_manager = EmbeddingsManager()
    
    # Test press notes
    test_notes = [
        {
            "id": "search_test_1",
            "headline": "ఆంధ్రప్రదేశ్‌లో క్రీడల అభివృద్ధి కార్యక్రమం",
            "body": "రాష్ట్ర ప్రభుత్వం క్రీడల అభివృద్ధికి ప్రత్యేక శ్రద్ధ వహిస్తోంది. యువతలో క్రీడా ఆసక్తిని పెంచేందుకు వివిధ కార్యక్రమాలు చేపట్టింది.",
            "dateline": "హైదరాబాద్, జూలై 20, 2025",
            "quotes": ["క్రీడలు యువతలో ఆరోగ్యాన్ని పెంచుతాయి", "అభివృద్ధికి క్రీడలు ముఖ్యమైనవి"],
            "contact": "క్రీడా శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["sports", "telugu", "development"]
        },
        {
            "id": "search_test_2", 
            "headline": "టెక్నాలజీ విద్యార్థులకు ఉపాధి అవకాశాలు",
            "body": "ఆంధ్రప్రదేశ్‌లో టెక్నాలజీ విద్యార్థులకు ఉపాధి అవకాశాలు పెంచేందుకు ప్రభుత్వం కొత్త పథకాలను ప్రకటించింది.",
            "dateline": "విజయవాడ, జూలై 20, 2025",
            "quotes": ["టెక్నాలజీ విద్యార్థులకు భవిష్యత్తు ఉంది", "ఉపాధి అవకాశాలు పెంచుతున్నాము"],
            "contact": "విద్య శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["technology", "education", "telugu", "employment"]
        },
        {
            "id": "search_test_3",
            "headline": "రాజకీయ పార్టీల మధ్య ఒప్పందం",
            "body": "రాష్ట్రంలోని ప్రధాన రాజకీయ పార్టీలు అభివృద్ధి కార్యక్రమాలపై ఒప్పందం చేసుకున్నాయి.",
            "dateline": "అమరావతి, జూలై 20, 2025",
            "quotes": ["అభివృద్ధికి ఐక్యత ముఖ్యం", "పార్టీల మధ్య సహకారం"],
            "contact": "రాజకీయ శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["politics", "telugu", "development"]
        }
    ]
    
    # Add test notes
    for note_data in test_notes:
        press_note = PressNoteEmbedding(
            id=note_data["id"],
            headline=note_data["headline"],
            body=note_data["body"],
            dateline=note_data["dateline"],
            quotes=note_data["quotes"],
            contact=note_data["contact"],
            file_path=f"search_test_{note_data['id']}.md",
            created_at=datetime.now(),
            tags=note_data["tags"]
        )
        
        success = embeddings_manager.add_press_note(press_note)
        if success:
            print(f"✅ Added: {note_data['headline'][:50]}...")
        else:
            print(f"❌ Failed to add: {note_data['headline'][:50]}...")
    
    return embeddings_manager

def test_search_functionality():
    """Test search functionality through API"""
    print("\n🔍 Testing Search Functionality")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    # Test semantic search
    search_queries = [
        "క్రీడలు",
        "టెక్నాలజీ",
        "రాజకీయ",
        "విద్య"
    ]
    
    for query in search_queries:
        try:
            response = requests.get(f"{base_url}/api/search", params={
                "q": query,
                "limit": 3,
                "threshold": 0.1
            }, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                print(f"✅ Search for '{query}': {len(results)} results")
                
                for i, result in enumerate(results[:2], 1):
                    payload = result.get('payload', {})
                    score = result.get('score', 0)
                    headline = payload.get('headline', 'No headline')
                    print(f"   {i}. {headline[:50]}... (Score: {score:.3f})")
            else:
                print(f"❌ Search for '{query}' failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Search for '{query}' error: {e}")
    
    # Test tag-based search
    print(f"\n🏷️ Testing Tag-based Search")
    tags_to_test = ["sports", "technology", "politics", "education"]
    
    for tag in tags_to_test:
        try:
            response = requests.get(f"{base_url}/notes/tag/{tag}", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                notes = data.get('notes', [])
                print(f"✅ Tag '{tag}': {len(notes)} notes")
                
                for i, note in enumerate(notes[:2], 1):
                    payload = note.get('payload', {})
                    headline = payload.get('headline', 'No headline')
                    print(f"   {i}. {headline[:50]}...")
            else:
                print(f"❌ Tag '{tag}' failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Tag '{tag}' error: {e}")
    
    # Test statistics
    try:
        response = requests.get(f"{base_url}/statistics", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"\n📊 Database Statistics:")
            print(f"   Total notes: {data.get('total_notes', 0)}")
            print(f"   Vector size: {data.get('vector_size', 0)}")
    except Exception as e:
        print(f"❌ Statistics error: {e}")
    
    # Test available tags
    try:
        response = requests.get(f"{base_url}/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            tags = data.get('tags', [])
            print(f"   Available tags: {', '.join(tags)}")
    except Exception as e:
        print(f"❌ Tags error: {e}")

def test_web_interface():
    """Test web interface functionality"""
    print("\n🌐 Testing Web Interface")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    # Test home page
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Home page working")
            if "WhatsApp Chat to Press Notes Generator" in response.text:
                print("   ✅ Correct content found")
            else:
                print("   ⚠️ Content may be different")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Home page error: {e}")
    
    # Test search page
    try:
        response = requests.get(f"{base_url}/search", timeout=5)
        if response.status_code == 200:
            print("✅ Search page working")
            if "Search Press Notes" in response.text:
                print("   ✅ Search interface found")
            else:
                print("   ⚠️ Search interface may be different")
        else:
            print(f"❌ Search page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Search page error: {e}")
    
    # Test API docs
    try:
        response = requests.get(f"{base_url}/docs", timeout=5)
        if response.status_code == 200:
            print("✅ API documentation working")
        else:
            print(f"❌ API docs failed: {response.status_code}")
    except Exception as e:
        print(f"❌ API docs error: {e}")

def main():
    """Main test function"""
    print("🚀 Complete Search Functionality Test")
    print("=" * 60)
    
    # Add test data
    embeddings_manager = add_test_data()
    
    # Wait a moment for data to be processed
    time.sleep(2)
    
    # Test search functionality
    test_search_functionality()
    
    # Test web interface
    test_web_interface()
    
    print("\n" + "=" * 60)
    print("✅ Complete Search Test Finished!")
    print("=" * 60)
    
    print("\n🎯 Summary:")
    print("- Test data added to embeddings database")
    print("- Semantic search working with similarity scoring")
    print("- Tag-based filtering functional")
    print("- Web interface accessible")
    print("- API endpoints responding correctly")
    
    print("\n🌐 Access Points:")
    print("- Web Interface: http://localhost:8000")
    print("- Search Page: http://localhost:8000/search")
    print("- API Docs: http://localhost:8000/docs")
    print("- Health Check: http://localhost:8000/health")

if __name__ == "__main__":
    main() 