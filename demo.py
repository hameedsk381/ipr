#!/usr/bin/env python3
"""
Demo script for WhatsApp Chat to Press Notes Generator with Qdrant Embeddings
"""

import os
import json
from datetime import datetime
from pathlib import Path

from embeddings import EmbeddingsManager, MediaMatcher, PressNoteEmbedding

def demo_embeddings():
    """Demonstrate embeddings functionality"""
    print("🚀 Starting Embeddings Demo")
    print("=" * 50)
    
    # Initialize embeddings manager
    print("📊 Initializing Qdrant vector database...")
    embeddings_manager = EmbeddingsManager()
    media_matcher = MediaMatcher(embeddings_manager)
    
    # Create sample press notes
    sample_notes = [
        {
            "id": "demo_1",
            "headline": "ఆంధ్రప్రదేశ్‌లో క్రీడల అభివృద్ధి కార్యక్రమం",
            "body": "రాష్ట్ర ప్రభుత్వం క్రీడల అభివృద్ధికి ప్రత్యేక శ్రద్ధ వహిస్తోంది. యువతలో క్రీడా ఆసక్తిని పెంచేందుకు వివిధ కార్యక్రమాలు చేపట్టింది.",
            "dateline": "హైదరాబాద్, జూలై 20, 2025",
            "quotes": ["క్రీడలు యువతలో ఆరోగ్యాన్ని పెంచుతాయి", "అభివృద్ధికి క్రీడలు ముఖ్యమైనవి"],
            "contact": "క్రీడా శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["sports", "telugu", "development"]
        },
        {
            "id": "demo_2", 
            "headline": "టెక్నాలజీ విద్యార్థులకు ఉపాధి అవకాశాలు",
            "body": "ఆంధ్రప్రదేశ్‌లో టెక్నాలజీ విద్యార్థులకు ఉపాధి అవకాశాలు పెంచేందుకు ప్రభుత్వం కొత్త పథకాలను ప్రకటించింది.",
            "dateline": "విజయవాడ, జూలై 20, 2025",
            "quotes": ["టెక్నాలజీ విద్యార్థులకు భవిష్యత్తు ఉంది", "ఉపాధి అవకాశాలు పెంచుతున్నాము"],
            "contact": "విద్య శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["technology", "education", "telugu", "employment"]
        },
        {
            "id": "demo_3",
            "headline": "రాజకీయ పార్టీల మధ్య ఒప్పందం",
            "body": "రాష్ట్రంలోని ప్రధాన రాజకీయ పార్టీలు అభివృద్ధి కార్యక్రమాలపై ఒప్పందం చేసుకున్నాయి.",
            "dateline": "అమరావతి, జూలై 20, 2025",
            "quotes": ["అభివృద్ధికి ఐక్యత ముఖ్యం", "పార్టీల మధ్య సహకారం"],
            "contact": "రాజకీయ శాఖ, ఆంధ్రప్రదేశ్",
            "tags": ["politics", "telugu", "development"]
        }
    ]
    
    # Add sample notes to embeddings database
    print("📝 Adding sample press notes to vector database...")
    for note_data in sample_notes:
        press_note = PressNoteEmbedding(
            id=note_data["id"],
            headline=note_data["headline"],
            body=note_data["body"],
            dateline=note_data["dateline"],
            quotes=note_data["quotes"],
            contact=note_data["contact"],
            file_path=f"demo_{note_data['id']}.md",
            created_at=datetime.now(),
            tags=note_data["tags"]
        )
        
        success = embeddings_manager.add_press_note(press_note)
        if success:
            print(f"✅ Added: {note_data['headline'][:50]}...")
        else:
            print(f"❌ Failed to add: {note_data['headline'][:50]}...")
    
    print("\n" + "=" * 50)
    print("🔍 Testing Search Functionality")
    print("=" * 50)
    
    # Test semantic search
    search_queries = [
        "క్రీడలు",
        "టెక్నాలజీ ఉపాధి",
        "రాజకీయ అభివృద్ధి",
        "విద్యార్థులకు అవకాశాలు"
    ]
    
    for query in search_queries:
        print(f"\n🔎 Searching for: '{query}'")
        results = embeddings_manager.search_similar(query, limit=3, score_threshold=0.5)
        
        if results:
            for i, result in enumerate(results, 1):
                payload = result["payload"]
                score = result["score"]
                print(f"  {i}. {payload['headline']} (Score: {score:.3f})")
        else:
            print("  No results found")
    
    print("\n" + "=" * 50)
    print("🏷️ Testing Tag-based Search")
    print("=" * 50)
    
    # Test tag-based search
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
    
    print("\n" + "=" * 50)
    print("📊 Database Statistics")
    print("=" * 50)
    
    # Show statistics
    stats = embeddings_manager.get_statistics()
    print(f"Total notes in database: {stats.get('total_points', 0)}")
    print(f"Vector size: {stats.get('vector_size', 0)}")
    print(f"Distance metric: {stats.get('distance', 'Unknown')}")
    
    # Show all available tags
    all_notes = embeddings_manager.get_all_press_notes(100)
    all_tags = set()
    for note in all_notes:
        tags = note["payload"].get("tags", [])
        all_tags.update(tags)
    
    print(f"Available tags: {', '.join(sorted(all_tags))}")
    
    print("\n" + "=" * 50)
    print("🎯 Testing Media Matching")
    print("=" * 50)
    
    # Test media matching
    sample_press_note = PressNoteEmbedding(
        id="media_test",
        headline="క్రీడల అభివృద్ధి",
        body="క్రీడల అభివృద్ధికి ప్రభుత్వం చేస్తున్న కృషి",
        dateline="హైదరాబాద్, జూలై 20, 2025",
        quotes=[],
        contact="క్రీడా శాఖ",
        file_path="media_test.md",
        created_at=datetime.now(),
        tags=["sports", "telugu"]
    )
    
    # Create sample media files for testing
    media_dir = Path("data/Media")
    media_dir.mkdir(exist_ok=True)
    
    sample_media_files = [
        "sports_event_2025.jpg",
        "cricket_match.jpg", 
        "technology_conference.jpg",
        "political_meeting.jpg"
    ]
    
    for filename in sample_media_files:
        file_path = media_dir / filename
        file_path.touch()  # Create empty file
    
    print("📁 Testing media matching with sample files...")
    matches = media_matcher.find_best_matches("data/Media", sample_press_note, threshold=0.1)
    
    if matches:
        print("🎯 Best media matches:")
        for filename, similarity in matches:
            print(f"  📸 {filename} (Similarity: {similarity:.3f})")
    else:
        print("  No media matches found")
    
    print("\n" + "=" * 50)
    print("✅ Demo Completed Successfully!")
    print("=" * 50)
    
    print("\n🚀 Next Steps:")
    print("1. Start the FastAPI server: python run.py")
    print("2. Visit http://localhost:8000 for the web interface")
    print("3. Visit http://localhost:8000/search for advanced search")
    print("4. Visit http://localhost:8000/docs for API documentation")
    
    return embeddings_manager

if __name__ == "__main__":
    demo_embeddings() 