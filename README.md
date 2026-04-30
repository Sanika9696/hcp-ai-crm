# HCP AI-First CRM

An intelligent CRM system designed specifically for pharmaceutical field sales teams to manage Healthcare Professional (HCP) interactions using AI-powered natural language processing.

## 🚀 Project Overview

This AI-first CRM transforms how pharmaceutical sales representatives log and manage their interactions with healthcare professionals. Instead of manual form filling, users can simply describe their interactions in natural language, and the AI automatically extracts and populates all relevant fields.

### Key Features

- **🤖 AI-Powered Logging**: Describe interactions conversationally, AI extracts all details automatically
- **📊 Smart Form Population**: Automatic population of HCP name, date, product discussed, sentiment, interaction type, and materials shared
- **🔍 Natural Language Processing**: Advanced LLM capabilities for accurate information extraction
- **📝 Professional Note Generation**: AI generates professional CRM notes automatically
- **🎯 Interaction History**: Track and summarize past interactions with specific HCPs
- **💡 Action Recommendations**: Get AI-powered suggestions for next steps based on interaction data
- **🔄 Real-time Updates**: Live form highlighting when AI updates fields
- **📱 Responsive Design**: Modern, clean interface optimized for desktop use

## 🛠 Tech Stack

### Frontend
- **React 19** with modern hooks and patterns
- **Redux Toolkit** for state management
- **Vite** for fast development and building
- **Vanilla CSS** with custom design system
- **Axios** for API communication

### Backend
- **FastAPI** for high-performance API development
- **LangGraph** for AI agent orchestration
- **Groq API** (Llama 3.1 models) for AI processing
- **SQLAlchemy** for database ORM
- **Pydantic** for data validation and serialization

### Database
- **PostgreSQL** for robust data storage
- **Migrations** for schema management

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Node.js** 18+ 
- **Python** 3.9+
- **PostgreSQL** 12+
- **Groq API Key** (free from [console.groq.com](https://console.groq.com))

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd hcp-ai-crm
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
```

**Configure your `.env` file:**
```env
# Required: Groq API Key for AI functionality
GROQ_API_KEY=your_groq_api_key_here

# Database connection
DATABASE_URL=postgresql://your_username@localhost:5432/hcp_crm

# Optional: Override default database URL
# DATABASE_URL=postgresql+psycopg2://your_username:your_password@localhost:5432/hcp_crm
```

**Start the backend server:**
```bash
python main.py
# Server will run on http://localhost:8000
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create environment file (optional)
echo "VITE_API_URL=http://localhost:8000/api" > .env
```

**Start the frontend development server:**
```bash
npm run dev
# Application will run on http://localhost:5173
```

## 🤖 AI Tools & Capabilities

The system uses a sophisticated LangGraph agent with 5 specialized tools:

### 1. **log_interaction**
- **Purpose**: Automatically extract interaction details from natural language
- **Input**: Natural language description of an HCP interaction
- **Output**: Structured data populating all form fields
- **Example**: "I met Dr. Johnson today about our cardiovascular drug, he seemed interested and I shared the clinical data brochure"

### 2. **edit_interaction**
- **Purpose**: Update specific fields in existing interactions
- **Input**: Edit instructions and interaction ID
- **Output**: Updated interaction record
- **Example**: "Change the sentiment to neutral and add that I also shared a product sample"

### 3. **summarize_interaction**
- **Purpose**: Generate professional CRM notes
- **Input**: Interaction ID
- **Output**: Professional 2-3 sentence summary
- **Example**: "Regenerate notes for interaction #3"

### 4. **get_hcp_history**
- **Purpose**: Retrieve and summarize past interactions with specific HCP
- **Input**: HCP name
- **Output**: Complete interaction history with trends and insights
- **Example**: "Show me all my interactions with Dr. Smith"

### 5. **suggest_next_action**
- **Purpose**: Recommend prioritized next steps based on interaction data
- **Input**: Interaction ID
- **Output**: 3 prioritized action items with reasoning
- **Example**: "What should I do next after meeting Dr. Johnson?"

## 💬 Example Usage

### Logging a New Interaction
```
User: "I had a meeting with Dr. Sarah Smith today about our new diabetes medication. She was very interested and asked lots of questions. I shared the clinical data brochure and left a product sample. The sentiment was definitely positive."

AI Response: Automatically populates:
- HCP Name: Dr. Sarah Smith
- Date: Today's date
- Product Discussed: New diabetes medication
- Sentiment: Positive
- Interaction Type: In-Person
- Materials Shared: Clinical Data, Product Sample
- Notes: Professional summary generated
- Status: Logged
```

### Editing Existing Data
```
User: "Actually, that was Dr. Sarah Johnson, not Smith. And the interaction was virtual, not in-person."

AI Response: Updates the specific fields while keeping other data intact.
```

### Getting Action Recommendations
```
User: "What should I do next after my interaction with Dr. Johnson?"

AI Response: 
1. Follow up in 2 weeks with additional clinical data (High Priority)
2. Schedule a virtual demo for her team (Medium Priority)  
3. Send samples to her colleagues (Low Priority)
```

## 🏗 Project Structure

```
hcp-ai-crm/
├── backend/
│   ├── agent/                 # AI agent and tools
│   │   ├── graph.py          # LangGraph agent definition
│   │   └── tools.py          # AI tool implementations
│   ├── app/                   # FastAPI app modules
│   ├── routers/               # API route definitions
│   ├── models.py              # SQLAlchemy models
│   ├── schemas.py             # Pydantic schemas
│   ├── database.py            # Database configuration
│   ├── main.py                # FastAPI application entry
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── ChatPanel/     # AI chat interface
│   │   │   └── FormPanel/     # Interaction form
│   │   ├── store/             # Redux store
│   │   │   └── slices/        # Redux slices
│   │   └── services/         # API services
│   ├── package.json           # Node.js dependencies
│   └── vite.config.js         # Vite configuration
└── README.md
```

## 🔧 Development

### Running Tests
```bash
# Backend tests
cd backend
python -m pytest

# Frontend tests  
cd frontend
npm test
```

### Database Migrations
```bash
cd backend
python -c "from database import engine, Base; Base.metadata.create_all(bind=engine)"
```

### Environment Variables

**Backend (.env):**
- `GROQ_API_KEY`: Required for AI functionality
- `DATABASE_URL`: PostgreSQL connection string

**Frontend (.env):**
- `VITE_API_URL`: Backend API URL (default: http://localhost:8000/api)

## 🐛 Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure backend allows your frontend origin (localhost:5173)
2. **Database Connection**: Verify PostgreSQL is running and credentials are correct
3. **AI Rate Limits**: Groq free tier has limits - consider upgrading for production
4. **Missing Form Data**: Check backend logs for tool execution errors

### Debug Mode

Enable debug logging by setting environment variable:
```bash
export DEBUG=true
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **OpenAPI Spec**: http://localhost:8000/openapi.json

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Review the API documentation at `/docs`
3. Check backend logs for detailed error messages
4. Open an issue on GitHub with detailed information

## 🚀 Production Deployment

For production deployment:

1. Set up a production PostgreSQL database
2. Configure environment variables securely
3. Use a production-grade web server (Gunicorn + Nginx)
4. Set up SSL certificates
5. Configure CORS for your production domain
6. Consider using a Groq API key with higher rate limits

---

**Built with ❤️ for pharmaceutical sales teams**
