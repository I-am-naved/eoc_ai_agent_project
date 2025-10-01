# EOC AI Agent - Emergency Operations Centre Assistant

A comprehensive AI-powered emergency management system with Retrieval-Augmented Generation (RAG), role-based access control, and modern web interface.

## 🚀 Features

### Core Capabilities
- **AI-Powered Assistant**: Intelligent voice and text-based emergency response guidance
- **RAG System**: Document-grounded responses using community-specific emergency plans
- **Role-Based Access**: EOC Director, Information Officer, Risk Officer, and other specialized roles
- **Document Processing**: OCR, text extraction, and intelligent chunking of emergency documents
- **Voice Integration**: Speech recognition and text-to-speech capabilities
- **Multi-Language Support**: Conversational interface in multiple languages

### EOC Functions
- **EOC Director**: Overall management and senior decision making
- **Information Officer**: Public messaging and information management
- **Risk Officer**: Risk monitoring and assessment
- **Liaison Officer**: External agency connections
- **Operations Section**: Site-level activity support
- **Planning Section**: Resource tracking and situation reporting
- **Logistics Section**: Procurement and supply management
- **Finance Section**: Financial expenditure tracking

### Technical Features
- **Modern React Frontend**: Clean, responsive interface with real-time updates
- **FastAPI Backend**: High-performance API with async processing
- **Firebase Integration**: Authentication, database, and file storage
- **Vector Database**: Semantic search and document retrieval
- **Document Processing Pipeline**: OCR, text extraction, chunking, and embeddings
- **RESTful API**: Comprehensive API for all EOC functions

## 🏗️ Architecture

```
[User Browser/Voice] -> [React Frontend] -> [FastAPI Backend]
                                 |-> [Firebase Auth & DB]
                                 |-> [Document Processor: OCR -> Chunk -> Embed]
                                 |-> [Vector DB: Pinecone/Weaviate]
                                 |-> [OpenAI API: Embeddings + GPT-4]
                                 |-> [EOC Manager: Role-based Logic]
```

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- Firebase project
- OpenAI API key
- Tesseract OCR (for document processing)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd eoc-ai-agent
```

### 2. Backend Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the backend
python backend/main.py
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm start
```

### 4. Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## ⚙️ Configuration

### Environment Variables (.env)
```env
# Firebase Configuration
FIREBASE_PROJECT_ID=your-firebase-project-id
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000

# Voice Processing
SPEECH_RECOGNITION_LANGUAGE=en-US
TTS_VOICE_ID=default

# Security
SECRET_KEY=your-secret-key-here
JWT_SECRET=your-jwt-secret-here
```

### Firebase Setup
1. Create a Firebase project
2. Enable Authentication, Firestore, and Storage
3. Download service account key as `firebase-service-account.json`
4. Place in project root directory

### OpenAI Setup
1. Get API key from OpenAI platform
2. Add to `.env` file
3. Ensure sufficient credits for embeddings and chat completions

## 📚 Usage

### 1. Role Selection
- Select your EOC role from the dropdown
- Each role has specific permissions and procedures
- Role affects AI responses and available features

### 2. Document Upload
- Upload emergency plans, procedures, and resources
- Documents are automatically processed with OCR
- Text is chunked and embedded for RAG system
- Role-specific access controls apply

### 3. AI Assistant
- Ask questions about emergency procedures
- Get role-specific guidance and responses
- Voice input and output supported
- Responses are grounded in uploaded documents

### 4. Incident Management
- Create and track incidents
- Assign to specific roles
- Generate automated reports
- Maintain communication logs

## 🔧 API Endpoints

### Chat
- `POST /api/chat` - Chat with AI assistant
- `GET /api/roles` - Get available EOC roles

### Documents
- `POST /api/documents/upload` - Upload and process document
- `GET /api/documents` - Get user's documents

### Incidents
- `POST /api/incidents` - Create new incident
- `GET /api/incidents` - Get user's incidents

### Resources
- `POST /api/resources` - Create new resource
- `GET /api/resources` - Get user's resources

### System
- `GET /api/health` - Health check
- `GET /api/status` - System status

## 🏗️ Development

### Project Structure
```
eoc-ai-agent/
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── context/         # EOC context and state
│   │   └── App.js          # Main app component
│   └── package.json
├── backend/                 # FastAPI backend
│   ├── main.py             # Main API server
│   ├── rag_system.py       # RAG implementation
│   ├── document_processor.py # Document processing
│   ├── eoc_manager.py      # EOC role management
│   └── firebase_config.py  # Firebase integration
├── requirements.txt         # Python dependencies
└── README.md
```

### Adding New Roles
1. Update `EOC_ROLES` in `frontend/src/context/EOCContext.js`
2. Add role logic in `backend/eoc_manager.py`
3. Update role-specific procedures and permissions

### Adding New Document Types
1. Add processor in `backend/document_processor.py`
2. Update supported types and MIME detection
3. Test with sample documents

## 🚀 Deployment

### Production Setup
1. Set up production Firebase project
2. Configure environment variables
3. Set up vector database (Pinecone/Weaviate)
4. Deploy backend to cloud provider
5. Deploy frontend to CDN/hosting service

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d
```

### Environment Variables for Production
```env
DEBUG=False
FIREBASE_PROJECT_ID=prod-project-id
OPENAI_API_KEY=prod-api-key
PINECONE_API_KEY=your-pinecone-key
PINECONE_ENVIRONMENT=your-pinecone-env
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation at `/docs`

## 🔮 Roadmap

- [ ] Advanced analytics and reporting
- [ ] Mobile app development
- [ ] Integration with external emergency systems
- [ ] Machine learning for incident prediction
- [ ] Advanced voice commands and natural language processing
- [ ] Multi-tenant support for multiple organizations
- [ ] Real-time collaboration features
- [ ] Advanced document management and versioning

## 🙏 Acknowledgments

- OpenAI for GPT-4 and embeddings API
- Firebase for backend services
- React community for frontend framework
- FastAPI for high-performance API framework
- Emergency management professionals for domain expertise