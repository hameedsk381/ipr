#!/usr/bin/env python3
"""
Add test data to embeddings database
"""

import os
from datetime import datetime
from pymongo import MongoClient
from embeddings import EmbeddingsManager, PressNoteEmbedding

# MongoDB setup
MONGO_URI = os.getenv("MONGO_URI", "mongodb://admin:wRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c@147.93.18.117:27017/pressnotes?authSource=admin&retryWrites=true&w=majority")
mongo_client = MongoClient(MONGO_URI)
db = mongo_client["ipr_db"]
notes_collection = db["press_notes"]

# Embeddings manager
embeddings_manager = EmbeddingsManager()

sample_notes = [
    {
        "headline": "CM to Inaugurate New Health Scheme Tomorrow",
        "dateline": "Hyderabad, 2024-06-08",
        "body": "The Chief Minister will inaugurate a new health scheme aimed at providing free medical care to the underprivileged. The event will be held at the Secretariat.",
        "quotes": ["This scheme will benefit lakhs of people across the state. - CM"],
        "boilerplate": "Ensuring health for all is our priority.",
        "contact": "Public Relations Officer, CMO",
        "tags": ["CM schedule", "New schemes", "Health"],
        "created_at": datetime.now(),
        "raw_input": {}
    },
    {
        "headline": "Minister Visits Flood-Affected Areas",
        "dateline": "Warangal, 2024-06-07",
        "body": "The Minister for Revenue visited several flood-affected villages, assuring all possible help and immediate relief measures.",
        "quotes": ["No one will be left without support. - Revenue Minister"],
        "boilerplate": "Government stands with the people in times of crisis.",
        "contact": "District Information Office",
        "tags": ["Ministers visits", "Welfare", "Development"],
        "created_at": datetime.now(),
        "raw_input": {}
    },
    {
        "headline": "Assembly Session to Discuss New Education Policy",
        "dateline": "Amaravati, 2024-06-09",
        "body": "The upcoming assembly session will focus on the new education policy and its implementation across the state.",
        "quotes": ["Education is the foundation of progress. - Education Minister"],
        "boilerplate": "Quality education for every child.",
        "contact": "Assembly Secretariat",
        "tags": ["Assembly sessions", "Education", "Politics"],
        "created_at": datetime.now(),
        "raw_input": {}
    },
    {
        "headline": "Sports Tournament Winners Felicitated by Minister",
        "dateline": "Vijayawada, 2024-06-06",
        "body": "Winners of the state-level sports tournament were felicitated by the Sports Minister in a grand ceremony.",
        "quotes": ["Our youth are making us proud. - Sports Minister"],
        "boilerplate": "Promoting sports and fitness among youth.",
        "contact": "Sports Authority of Andhra Pradesh",
        "tags": ["Sports", "Awards", "Events"],
        "created_at": datetime.now(),
        "raw_input": {}
    },
    {
        "headline": "Government Announces New Subsidy for Farmers",
        "dateline": "Nellore, 2024-06-05",
        "body": "A new subsidy scheme for farmers was announced to support agricultural growth and ensure better returns.",
        "quotes": ["Farmers are the backbone of our state. - Agriculture Minister"],
        "boilerplate": "Empowering farmers for a better tomorrow.",
        "contact": "Agriculture Department",
        "tags": ["New schemes", "Agriculture", "Welfare"],
        "created_at": datetime.now(),
        "raw_input": {}
    }
]

def main():
    for note in sample_notes:
        # Insert into MongoDB
        result = notes_collection.insert_one(note)
        note_id = str(result.inserted_id)
        # Add to embeddings DB
        embedding = PressNoteEmbedding(
            id=note_id,
            headline=note["headline"],
            body=note["body"],
            dateline=note["dateline"],
            quotes=note["quotes"],
            contact=note["contact"],
            file_path="",  # Use empty string instead of None
            created_at=note["created_at"],
            tags=note["tags"]
        )
        embeddings_manager.add_press_note(embedding)
        print(f"Inserted and embedded: {note['headline']}")

if __name__ == "__main__":
    main() 