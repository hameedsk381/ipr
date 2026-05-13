#!/usr/bin/env python3
"""
Embeddings module for WhatsApp Chat to Press Notes Generator
Uses Qdrant vector database and sentence transformers for semantic search
"""

import os
import json
import uuid
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from pathlib import Path

import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, 
    Filter, FieldCondition, MatchValue, Range
)
from sentence_transformers import SentenceTransformer
from pydantic import BaseModel

class PressNoteEmbedding(BaseModel):
    """Model for press note with embeddings"""
    id: str
    headline: str
    body: str
    dateline: str
    quotes: List[str]
    contact: str
    file_path: str
    created_at: datetime
    embedding: Optional[List[float]] = None
    tags: List[str] = []

class EmbeddingsManager:
    """Manages embeddings and vector search operations"""
    
    def __init__(self, collection_name: str = "press_notes"):
        self.collection_name = collection_name
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.vector_size = self.embedding_model.get_sentence_embedding_dimension()
        
        # Initialize Qdrant client
        self.client = QdrantClient(":memory:")  # In-memory for development
        # For production: self.client = QdrantClient("localhost", port=6333)
        
        self._create_collection()
    
    def _create_collection(self):
        """Create the vector collection if it doesn't exist"""
        try:
            self.client.get_collection(self.collection_name)
        except Exception:
            # Collection doesn't exist, create it
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE
                )
            )
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for given text"""
        embedding = self.embedding_model.encode(text)
        return embedding.tolist()
    
    def _create_search_text(self, press_note: PressNoteEmbedding) -> str:
        """Create searchable text from press note"""
        search_parts = [
            press_note.headline,
            press_note.body,
            press_note.dateline,
            " ".join(press_note.quotes),
            press_note.contact
        ]
        return " ".join(filter(None, search_parts))
    
    def add_press_note(self, press_note: PressNoteEmbedding) -> bool:
        """Add a press note to the vector database"""
        try:
            # Generate searchable text
            search_text = self._create_search_text(press_note)
            
            # Generate embedding
            embedding = self._generate_embedding(search_text)
            
            # Convert string ID to UUID if needed
            point_id = press_note.id
            if isinstance(point_id, str) and not self._is_valid_uuid(point_id):
                point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, point_id))
            
            # Create point for Qdrant
            point = PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "original_id": press_note.id,
                    "headline": press_note.headline,
                    "body": press_note.body,
                    "dateline": press_note.dateline,
                    "quotes": press_note.quotes,
                    "contact": press_note.contact,
                    "file_path": press_note.file_path,
                    "created_at": press_note.created_at.isoformat(),
                    "tags": press_note.tags,
                    "search_text": search_text
                }
            )
            
            # Insert into Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )
            
            return True
            
        except Exception as e:
            print(f"Error adding press note to embeddings: {e}")
            return False
    
    def _is_valid_uuid(self, val):
        """Check if a value is a valid UUID."""
        try:
            uuid.UUID(str(val))
            return True
        except ValueError:
            return False
    
    def search_similar(self, query: str, limit: int = 5, score_threshold: float = 0.7) -> List[Dict]:
        """Search for similar press notes"""
        try:
            # Generate query embedding
            query_embedding = self._generate_embedding(query)
            
            # Search in Qdrant
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                score_threshold=score_threshold
            )
            
            # Format results
            results = []
            for hit in search_result:
                results.append({
                    "id": hit.id,
                    "score": hit.score,
                    "payload": hit.payload
                })
            
            return results
            
        except Exception as e:
            print(f"Error searching embeddings: {e}")
            return []
    
    def search_by_tags(self, tags: List[str], limit: int = 10) -> List[Dict]:
        """Search press notes by tags"""
        try:
            # Create filter for tags
            tag_filters = []
            for tag in tags:
                tag_filters.append(
                    FieldCondition(
                        key="tags",
                        match=MatchValue(value=tag)
                    )
                )
            
            filter_condition = Filter(
                must=tag_filters
            )
            
            # Search with filter
            search_result = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=filter_condition,
                limit=limit
            )
            
            results = []
            for point in search_result[0]:
                results.append({
                    "id": point.id,
                    "payload": point.payload
                })
            
            return results
            
        except Exception as e:
            print(f"Error searching by tags: {e}")
            return []
    
    def get_all_press_notes(self, limit: int = 100) -> List[Dict]:
        """Get all press notes from the database"""
        try:
            search_result = self.client.scroll(
                collection_name=self.collection_name,
                limit=limit
            )
            
            results = []
            for point in search_result[0]:
                results.append({
                    "id": point.id,
                    "payload": point.payload
                })
            
            return results
            
        except Exception as e:
            print(f"Error getting all press notes: {e}")
            return []
    
    def delete_press_note(self, note_id: str) -> bool:
        """Delete a press note from the database"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=[note_id]
            )
            return True
        except Exception as e:
            print(f"Error deleting press note: {e}")
            return False
    
    def update_press_note(self, press_note: PressNoteEmbedding) -> bool:
        """Update an existing press note"""
        return self.add_press_note(press_note)  # Upsert operation
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                "total_points": collection_info.points_count,
                "vector_size": collection_info.config.params.vectors.size,
                "distance": collection_info.config.params.vectors.distance
            }
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}

class MediaMatcher:
    """Enhanced media matching using embeddings"""
    
    def __init__(self, embeddings_manager: EmbeddingsManager):
        self.embeddings_manager = embeddings_manager
        self.media_embeddings = {}  # Cache for media file embeddings
    
    def match_media_to_press_note(self, media_filename: str, press_note: PressNoteEmbedding) -> float:
        """Calculate similarity between media file and press note"""
        try:
            # Extract keywords from media filename
            media_keywords = self._extract_keywords_from_filename(media_filename)
            
            # Create media embedding
            if media_filename not in self.media_embeddings:
                media_embedding = self.embeddings_manager._generate_embedding(media_keywords)
                self.media_embeddings[media_filename] = media_embedding
            
            # Create press note embedding
            press_note_text = self.embeddings_manager._create_search_text(press_note)
            press_note_embedding = self.embeddings_manager._generate_embedding(press_note_text)
            
            # Calculate cosine similarity
            similarity = self._cosine_similarity(
                self.media_embeddings[media_filename],
                press_note_embedding
            )
            
            return similarity
            
        except Exception as e:
            print(f"Error matching media: {e}")
            return 0.0
    
    def _extract_keywords_from_filename(self, filename: str) -> str:
        """Extract meaningful keywords from media filename"""
        # Remove extension
        name = Path(filename).stem
        
        # Remove common prefixes/suffixes
        name = name.replace("IMG_", "").replace("VID_", "").replace("PIC_", "")
        
        # Split by common separators
        keywords = name.replace("_", " ").replace("-", " ").split()
        
        return " ".join(keywords)
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def find_best_matches(self, media_dir: str, press_note: PressNoteEmbedding, threshold: float = 0.3) -> List[Tuple[str, float]]:
        """Find best matching media files for a press note"""
        matches = []
        
        if not os.path.exists(media_dir):
            return matches
        
        for filename in os.listdir(media_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.mp4', '.mov', '.avi')):
                similarity = self.match_media_to_press_note(filename, press_note)
                if similarity >= threshold:
                    matches.append((filename, similarity))
        
        # Sort by similarity score (descending)
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches 