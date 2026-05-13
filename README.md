# WhatsApp Chat to Press Notes Generator

A comprehensive FastAPI web application that converts WhatsApp chat exports into professional press notes using AI.

## 🚀 Features

- **Web Interface**: Modern, responsive UI for easy file upload and processing
- **AI-Powered**: Uses OpenAI GPT-4 to enhance and format press notes
- **Real-time Processing**: Live status updates during processing
- **Vector Search**: Qdrant-powered semantic search with embeddings
- **Smart Media Matching**: AI-enhanced media file matching using similarity
- **Tag-based Filtering**: Automatic categorization and tag-based search
- **Multi-language Support**: Currently supports Telugu press notes
- **RESTful API**: Complete API documentation with Swagger UI
- **Advanced Search**: Natural language search with similarity scoring

## 🛠️ Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up Environment Variables
Create a `.env` file in the project root:

```env
# OpenAI API Configuration
OPENAI_API_KEY=your_actual_openai_api_key_here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7
```

**Get your OpenAI API key from:** https://platform.openai.com/api-keys

### 3. Project Structure
```
I & PR/
├── app.py                   # Main FastAPI application
├── config.py               # Configuration settings
├── run.py                  # Startup script
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html         # Web interface template
├── static/                # Static files (CSS, JS, images)
├── uploads/               # Uploaded chat files
├── generated_notes/       # Generated press notes
├── media_matched/         # Matched media files
├── data/Media/           # Media files from chat
└── scripts/              # Original command-line scripts
    ├── 1_parse_whatsapp_chat.py
    ├── 2_generate_press_note.py
    └── 3_match_media_files.py
```

## 🚀 Quick Start

### Web Application
```bash
python run.py
```

Then visit:
- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Command Line (Legacy)
```bash
# Parse WhatsApp chat
python scripts/1_parse_whatsapp_chat.py

# Generate press notes
python scripts/2_generate_press_note.py

# Match media files
python scripts/3_match_media_files.py
```

## 📚 API Endpoints

### Web Interface
- `GET /` - Main web interface
- `POST /upload` - Upload WhatsApp chat file
- `GET /status/{session_id}` - Get processing status
- `GET /download/{note_id}` - Download generated press note
- `GET /media/{filename}` - Download matched media file
- `GET /health` - Health check

### Usage Examples

#### Upload and Process File
```bash
curl -X POST "http://localhost:8000/upload" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@WhatsApp.txt"
```

#### Check Processing Status
```bash
curl -X GET "http://localhost:8000/status/{session_id}" \
     -H "accept: application/json"
```

## 🎯 How It Works

1. **Upload**: User uploads WhatsApp chat export (.txt file)
2. **Extract**: System automatically detects press notes in the chat
3. **Process**: AI enhances and formats each press note
4. **Embed**: Press notes are converted to vector embeddings for search
5. **Tag**: Automatic categorization using Telugu keywords
6. **Match**: AI-enhanced media file matching using similarity
7. **Search**: Vector-based semantic search with similarity scoring
8. **Download**: User can download formatted press notes and media

## 🔧 Configuration

Edit `config.py` to customize:
- OpenAI model settings
- File size limits
- Supported formats
- Language settings
- Session timeouts

## 📦 Dependencies

### Core Dependencies
- `fastapi`: Modern web framework
- `uvicorn`: ASGI server
- `langchain-openai`: OpenAI integration
- `pydantic`: Data validation
- `python-dotenv`: Environment management

### Vector Search Dependencies
- `qdrant-client`: Vector database client
- `sentence-transformers`: Text embeddings
- `numpy`: Numerical computing

### Web Dependencies
- `python-multipart`: File upload handling
- `aiofiles`: Async file operations
- `jinja2`: Template engine

## 🎨 Web Interface Features

- **Drag & Drop Upload**: Easy file upload interface
- **Real-time Progress**: Live processing status updates
- **Responsive Design**: Works on desktop and mobile
- **Modern UI**: Bootstrap 5 with custom styling
- **Error Handling**: User-friendly error messages

## 🔒 Security Features

- File type validation
- File size limits
- Session management
- Input sanitization
- Error handling

## 📝 Notes

- Supports WhatsApp chat exports in .txt format
- Generates professional Telugu press notes
- Automatically matches media files
- Processes files asynchronously
- Provides real-time status updates

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License. 