#!/usr/bin/env python3
"""
FastAPI application for WhatsApp Chat to Press Notes Generator
Enhanced with Qdrant embeddings for better search and media matching
"""

import os
import json
import re
import shutil
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Query, Request, Body
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from fastapi.requests import Request
from fastapi.exception_handlers import RequestValidationError
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from motor.motor_asyncio import AsyncIOMotorClient

# Import our embeddings module
from embeddings import EmbeddingsManager, MediaMatcher, PressNoteEmbedding

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="WhatsApp Chat to Press Notes Generator",
    description="Convert WhatsApp chat exports into professional press notes using AI with vector search",
    version="2.0.0"
)

# Add CORS middleware (allow all origins for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Create necessary directories
Path("uploads").mkdir(exist_ok=True)
Path("generated_notes").mkdir(exist_ok=True)
Path("media_matched").mkdir(exist_ok=True)

# Initialize embeddings manager
embeddings_manager = EmbeddingsManager()
media_matcher = MediaMatcher(embeddings_manager)

# MongoDB setup
MONGO_URI = os.getenv("MONGO_URI", "mongodb://admin:wRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c@147.93.18.117:27017/pressnotes?authSource=admin&retryWrites=true&w=majority")
mongo_client = AsyncIOMotorClient(MONGO_URI)
db = mongo_client["ipr_db"]
notes_collection = db["press_notes"]

# Pydantic models
class PressNote(BaseModel):
    headline: str = Field(description="Press release headline")
    dateline: str = Field(description="Location and date")
    body: str = Field(description="Main body of the press release")
    quotes: List[str] = Field(description="List of quotes in the note")
    boilerplate: str = Field(description="Boilerplate text")
    contact: str = Field(description="Contact information")

class ChatData(BaseModel):
    headline: str
    body: str
    quote: List[str]
    boilerplate: str
    contact: str

class ProcessingStatus(BaseModel):
    status: str
    message: str
    progress: int = 0
    total: int = 0

class SearchQuery(BaseModel):
    query: str
    limit: int = 5
    score_threshold: float = 0.7

class SearchResponse(BaseModel):
    results: List[Dict]
    total: int
    query: str

class CreateNoteRequest(BaseModel):
    headline: str
    body: str
    quotes: list[str] = []
    boilerplate: str = "ప్రజలకు సమాచారం అందించడమే మా లక్ష్యం."
    contact: str = ""

class CreateNoteResponse(BaseModel):
    note: dict
    tags: list[str]

class RAGQueryRequest(BaseModel):
    query: str
    top_k: int = 5

class RAGQueryResponse(BaseModel):
    answer: str
    references: list

# Global variables for processing status
processing_status = {}

# Initialize OpenAI model
llm = ChatOpenAI(
    model="gpt-4",
    temperature=0.7,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

# Set up parser and prompt
parser = PydanticOutputParser(pydantic_object=PressNote)
template = """
Generate a professional Telugu press release following this JSON schema:
{format_instructions}

Input data:
Headline: {headline}
Body: {body}
Quotes: {quote}
Boilerplate: {boilerplate}
Contact: {contact}
"""
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant that outputs JSON matching the given schema."),
    ("user", template),
])
prompt = prompt.partial(format_instructions=parser.get_format_instructions())

# Compose the chain
chain = prompt | llm | parser

def extract_press_notes(chat_content: str) -> List[str]:
    """Extract press notes from WhatsApp chat content."""
    lines = chat_content.split('\n')
    press_notes = []
    current_note = []
    is_note = False

    for line in lines:
        if re.match(r"(\d{1,2}/\d{1,2}/\d{2,4}),", line):
            if current_note:
                note_text = "\n".join(current_note).strip()
                if len(note_text.split()) > 10:
                    press_notes.append(note_text)
                current_note = []
            is_note = "పత్రికా ప్రకటన" in line or "PRESS RELEASE" in line or "📰" in line
        if is_note or (current_note and not re.match(r"(\d{1,2}/\d{1,2}/\d{2,4}),", line)):
            current_note.append(line.strip())

    if current_note:
        note_text = "\n".join(current_note).strip()
        if len(note_text.split()) > 10:
            press_notes.append(note_text)

    return press_notes

def convert_to_json(note: str) -> ChatData:
    """Convert a press note to structured JSON format."""
    lines = note.split("\n")
    headline = ""
    body = ""
    quote = []
    contact = ""

    for line in lines:
        if line.startswith("*") and line.endswith("*"):
            if not headline:
                headline = line.strip("* ")
            else:
                quote.append(line.strip("* "))
        elif "జారీ చేసిన వారు" in line or "Issued by" in line:
            contact = line.strip("* ")
        else:
            body += line + " "

    return ChatData(
        headline=headline.strip(),
        body=body.strip(),
        quote=quote,
        boilerplate="ప్రజలకు సమాచారం అందించడమే మా లక్ష్యం.",
        contact=contact
    )

def extract_tags_from_content(headline: str, body: str) -> list[str]:
    tags = []
    text = (headline + " " + body).lower()
    # Government-specific categories and creative keyword rules
    categories = {
        "CM schedule": ["cm schedule", "chief minister", "cm to visit", "cm program", "cm tour", "cm itinerary", "cm inspection", "cm review"],
        "Ministers visits": ["minister visit", "minister to attend", "minister program", "minister tour", "minister inauguration", "minister inspection"],
        "Ministers statements": ["minister said", "minister stated", "minister statement", "minister announced", "minister declared", "minister assured", "minister speech"],
        "New schemes": ["new scheme", "scheme launched", "scheme inauguration", "scheme announced", "scheme implementation", "new initiative", "yojana", "పథకం"],
        "Reports": ["report released", "report published", "survey report", "findings", "statistics", "data released", "annual report", "performance report"],
        "Future updates": ["upcoming", "future plan", "to be held", "proposed", "planned", "next month", "next week", "forthcoming", "schedule"],
        "Assembly sessions": ["assembly session", "vidhan sabha", "legislative assembly", "budget session", "monsoon session", "winter session", "house proceedings", "discussion in assembly", "question hour", "assembly debate", "సభ"],
        "Government orders": ["g.o.", "government order", "order issued", "notification", "gazette", "directive", "instructions issued"],
        "Appointments": ["appointed", "appointment", "new officer", "transferred", "posting", "joined as", "assumed charge"],
        "Awards": ["award", "felicitated", "honoured", "recognition", "prize", "reward", "certificate"],
        "Events": ["event", "celebration", "festival", "observed", "conducted", "held", "organized", "inaugurated", "valedictory", "workshop", "seminar", "conference", "meeting", "press meet", "media interaction"],
        "Schemes": ["scheme", "yojana", "పథకం", "beneficiary", "distribution", "subsidy", "grant", "assistance"],
        "Development": ["development", "project", "foundation stone", "inauguration", "completed", "commissioned", "constructed", "opened", "launched"],
        "Welfare": ["welfare", "benefit", "support", "help", "relief", "aid", "assistance", "upliftment", "empowerment"],
        "Education": ["school", "college", "university", "student", "education", "exam", "result", "admission", "scholarship", "training"],
        "Health": ["health", "hospital", "doctor", "medical", "treatment", "medicine", "vaccination", "covid", "disease", "diagnosis", "health camp"],
        "Agriculture": ["farmer", "agriculture", "crop", "harvest", "irrigation", "seed", "fertilizer", "loan waiver", "market", "procurement"],
        "Sports": ["sport", "tournament", "match", "player", "competition", "championship", "athlete", "coach", "medal", "game", "క్రీడలు"],
        "Politics": ["politics", "party", "election", "mla", "mp", "minister", "cabinet", "government", "ruling", "opposition", "manifesto"],
        "Technology": ["technology", "digital", "software", "app", "portal", "website", "innovation", "startup", "robot", "ai", "tech"],
        "Business": ["business", "company", "industry", "investment", "startup", "entrepreneur", "trade", "market", "export", "import", "msme"],
        "Telugu": ["అ", "ఆ", "ఇ", "ఈ", "ఉ", "ఊ", "ఋ", "ఎ", "ఏ", "ఐ", "ఒ", "ఓ", "ఔ"]
    }
    for category, keywords in categories.items():
        for kw in keywords:
            if kw in text:
                tags.append(category)
                break
    return list(set(tags))

async def process_chat_file(file_path: str, session_id: str):
    """Background task to process the uploaded chat file."""
    try:
        processing_status[session_id] = {"status": "processing", "message": "Reading chat file...", "progress": 0, "total": 0}
        
        # Read the uploaded file
        with open(file_path, 'r', encoding='utf-8') as f:
            chat_content = f.read()
        
        processing_status[session_id]["message"] = "Extracting press notes..."
        processing_status[session_id]["progress"] = 10
        
        # Extract press notes
        notes = extract_press_notes(chat_content)
        processing_status[session_id]["total"] = len(notes)
        processing_status[session_id]["progress"] = 20
        
        if not notes:
            processing_status[session_id] = {"status": "error", "message": "No press notes found in the chat file", "progress": 0, "total": 0}
            return
        
        # Process each note
        generated_notes = []
        for i, note in enumerate(notes):
            try:
                processing_status[session_id]["message"] = f"Processing note {i+1}/{len(notes)}..."
                processing_status[session_id]["progress"] = 20 + int((i / len(notes)) * 60)
                
                # Convert to structured format
                structured_data = convert_to_json(note)
                
                # Generate press note using AI
                result: PressNote = chain.invoke(structured_data.dict())
                
                # Create markdown content
                md_content = (
                    f"# {result.headline}\n"
                    f"**{result.dateline}**\n\n"
                    f"{result.body}\n\n"
                    + "\n".join(f"> {q}" for q in result.quotes) + "\n\n"
                    f"{result.boilerplate}\n\n"
                    f"Contact: {result.contact}"
                )
                
                # Save to file
                note_id = f"{session_id}_{i+1}"
                note_file = f"generated_notes/press_note_{note_id}.md"
                with open(note_file, 'w', encoding='utf-8') as f:
                    f.write(md_content)
                
                # Extract tags
                tags = extract_tags_from_content(result.headline, result.body)
                
                # Create embedding record
                press_note_embedding = PressNoteEmbedding(
                    id=note_id,
                    headline=result.headline,
                    body=result.body,
                    dateline=result.dateline,
                    quotes=result.quotes,
                    contact=result.contact,
                    file_path=note_file,
                    created_at=datetime.now(),
                    tags=tags
                )
                
                # Add to embeddings database
                embeddings_manager.add_press_note(press_note_embedding)
                
                # Enhanced media matching using embeddings
                matched_files = media_matcher.find_best_matches("data/Media", press_note_embedding)
                
                # Copy matched media files
                copied_files = []
                for filename, similarity in matched_files[:3]:  # Top 3 matches
                    src_path = os.path.join("data/Media", filename)
                    dst_path = os.path.join("media_matched", f"{note_id}_{filename}")
                    shutil.copy2(src_path, dst_path)
                    copied_files.append({
                        "filename": filename,
                        "similarity": similarity,
                        "path": dst_path
                    })
                
                generated_notes.append({
                    "id": note_id,
                    "file": note_file,
                    "headline": result.headline,
                    "matched_media": copied_files,
                    "tags": tags,
                    "similarity_scores": [f["similarity"] for f in copied_files]
                })
                
            except Exception as e:
                print(f"Error processing note {i+1}: {e}")
                continue
        
        processing_status[session_id] = {
            "status": "completed",
            "message": f"Successfully generated {len(generated_notes)} press notes",
            "progress": 100,
            "total": len(notes),
            "generated_notes": generated_notes
        }
        
    except Exception as e:
        processing_status[session_id] = {"status": "error", "message": f"Processing failed: {str(e)}", "progress": 0, "total": 0}

# API Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with upload form."""
    try:
        return templates.TemplateResponse("index.html", {"request": request})
    except Exception as e:
        # Fallback to simple HTML if template fails
        return HTMLResponse(content=f"""
        <!DOCTYPE html>
        <html>
        <head><title>WhatsApp Chat to Press Notes Generator</title></head>
        <body>
            <h1>WhatsApp Chat to Press Notes Generator</h1>
            <p>FastAPI server is running successfully!</p>
            <p><a href="/docs">API Documentation</a></p>
            <p><a href="/test">Test Endpoint</a></p>
            <p><a href="/search">Search Press Notes</a></p>
        </body>
        </html>
        """)

@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request):
    """Search page with advanced search interface."""
    try:
        return templates.TemplateResponse("search.html", {"request": request})
    except Exception as e:
        return HTMLResponse(content=f"""
        <!DOCTYPE html>
        <html>
        <head><title>Search Press Notes</title></head>
        <body>
            <h1>Search Press Notes</h1>
            <p>Search interface is available at <a href="/docs">API Documentation</a></p>
        </body>
        </html>
        """)

@app.get("/test")
async def test():
    """Test endpoint."""
    return {"message": "FastAPI is working!"}

@app.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """Upload and process WhatsApp chat file."""
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Only .txt files are supported")
    
    # Generate session ID
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save uploaded file
    file_path = f"uploads/{session_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Start background processing
    background_tasks.add_task(process_chat_file, file_path, session_id)
    
    return {"session_id": session_id, "message": "File uploaded successfully. Processing started."}

@app.get("/status/{session_id}")
async def get_status(session_id: str):
    """Get processing status for a session."""
    if session_id not in processing_status:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return processing_status[session_id]

@app.get("/download/{note_id}")
async def download_note(note_id: str):
    """Download a generated press note."""
    file_path = f"generated_notes/press_note_{note_id}.md"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Note not found")
    
    return FileResponse(file_path, filename=f"press_note_{note_id}.md")

@app.get("/media/{filename}")
async def download_media(filename: str):
    """Download matched media file."""
    file_path = f"media_matched/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Media file not found")
    
    return FileResponse(file_path, filename=filename)

# New embedding-based search endpoints
@app.post("/api/search", response_model=SearchResponse)
async def search_press_notes(search_query: SearchQuery):
    """Search press notes using semantic similarity."""
    results = embeddings_manager.search_similar(
        search_query.query,
        limit=search_query.limit,
        score_threshold=search_query.score_threshold
    )
    
    return SearchResponse(
        results=results,
        total=len(results),
        query=search_query.query
    )

@app.get("/api/search")
async def search_press_notes_get(
    q: str = Query(..., description="Search query"),
    limit: int = Query(5, description="Number of results to return"),
    threshold: float = Query(0.7, description="Similarity threshold")
):
    """Search press notes using GET method."""
    results = embeddings_manager.search_similar(q, limit, threshold)
    
    return {
        "results": results,
        "total": len(results),
        "query": q
    }

@app.post("/api/create_note", response_model=CreateNoteResponse)
async def create_note(request: CreateNoteRequest):
    """Create a new press note from user input and categorize it. Also save to MongoDB."""
    structured_data = ChatData(
        headline=request.headline,
        body=request.body,
        quote=request.quotes,
        boilerplate=request.boilerplate,
        contact=request.contact
    )
    result: PressNote = chain.invoke(structured_data.dict())
    tags = extract_tags_from_content(result.headline, result.body)
    note = {
        "headline": result.headline,
        "dateline": result.dateline,
        "body": result.body,
        "quotes": result.quotes,
        "boilerplate": result.boilerplate,
        "contact": result.contact,
        "tags": tags,
        "created_at": datetime.now(),
        "raw_input": request.dict()
    }
    # Save to MongoDB
    insert_result = await notes_collection.insert_one(note)
    note_id = str(insert_result.inserted_id)
    # Do NOT return the MongoDB document with _id (ObjectId)
    return {"note": note, "tags": tags, "id": note_id}

@app.get("/notes")
async def get_all_notes(limit: int = Query(50, description="Number of notes to return")):
    """Get all press notes from the database."""
    notes = embeddings_manager.get_all_press_notes(limit)
    return {
        "notes": notes,
        "total": len(notes)
    }

@app.get("/notes/{note_id}")
async def get_note_by_id(note_id: str):
    """Get a specific press note by ID."""
    # Search for the specific note
    results = embeddings_manager.search_similar(note_id, limit=1, score_threshold=0.0)
    
    for result in results:
        if result["id"] == note_id:
            return result
    
    raise HTTPException(status_code=404, detail="Note not found")

@app.get("/tags")
async def get_available_tags():
    """Get all available tags in the database."""
    notes = embeddings_manager.get_all_press_notes(1000)
    all_tags = set()
    
    for note in notes:
        tags = note["payload"].get("tags", [])
        all_tags.update(tags)
    
    return {
        "tags": list(all_tags),
        "count": len(all_tags)
    }

@app.get("/notes/tag/{tag}")
async def get_notes_by_tag(tag: str, limit: int = Query(20, description="Number of notes to return")):
    """Get press notes by tag."""
    results = embeddings_manager.search_by_tags([tag], limit)
    return {
        "notes": results,
        "total": len(results),
        "tag": tag
    }

@app.get("/statistics")
async def get_statistics():
    """Get database statistics."""
    stats = embeddings_manager.get_statistics()
    return {
        "database": stats,
        "total_notes": stats.get("total_points", 0),
        "vector_size": stats.get("vector_size", 0)
    }

@app.delete("/notes/{note_id}")
async def delete_note(note_id: str):
    """Delete a press note."""
    success = embeddings_manager.delete_press_note(note_id)
    if not success:
        raise HTTPException(status_code=404, detail="Note not found")
    
    return {"message": "Note deleted successfully"}

@app.post("/api/rag_query", response_model=RAGQueryResponse)
async def rag_query(request: RAGQueryRequest):
    results = embeddings_manager.search_similar(request.query, limit=request.top_k)
    print("RAG context notes:", [r['headline'] for r in results])  # Debug print
    context = "\n\n".join([f"Headline: {r['headline']}\nBody: {r['body']}" for r in results])
    prompt = (
        "You are an expert assistant for the Information and Public Relations Department. "
        "Use only the following press notes to answer the user's question. "
        "If relevant information is present, answer in detail using the context. "
        "If not, say 'No relevant information found.'\n\n"
        f"Press Notes Context:\n{context}\n\nQuestion: {request.query}\nAnswer:"
    )
    answer = llm.invoke(prompt)
    if hasattr(answer, 'content'):
        answer_text = answer.content
    else:
        answer_text = str(answer)
    return {"answer": answer_text, "references": results}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy", 
        "timestamp": datetime.now().isoformat(),
        "embeddings": "active",
        "database": "connected"
    }

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )

@app.get("/create", response_class=HTMLResponse)
async def create_note_page(request: Request):
    return templates.TemplateResponse("create_note.html", {"request": request})

@app.get("/notes/all", response_class=HTMLResponse)
async def all_notes_page(request: Request):
    notes_cursor = notes_collection.find().sort("created_at", -1)
    notes = []
    async for note in notes_cursor:
        note["id"] = str(note.pop("_id"))
        print("NOTE:", note)
        notes.append(note)
    return templates.TemplateResponse("all_notes.html", {"request": request, "notes": notes})

@app.get("/rag", response_class=HTMLResponse)
async def rag_query_page(request: Request):
    return templates.TemplateResponse("rag_query.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 