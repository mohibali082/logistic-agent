# AI Voice Agent Dashboard

A full-stack web application that allows non-technical administrators to configure, test, and review calls made by an adaptive AI voice agent for truck dispatch operations.

## 🏗️ Architecture & Design Choices

### **Technology Stack**
- **Frontend**: React + TypeScript + Vite + Tailwind CSS + shadcn/ui
- **Backend**: FastAPI + Python + SQLite
- **AI Services**: OpenAI GPT-4o-mini + Retell AI
- **Database**: SQLite (lightweight, embedded)

### **Key Design Decisions**

#### **1. Scenario-Based Architecture**
Rather than a one-size-fits-all approach, the system uses **scenario templates** that define:
- Custom conversation prompts with dynamic variable injection
- Specific JSON schemas for data extraction
- Emergency detection and escalation workflows

**Why**: Truck dispatch has distinct call types (routine check-ins vs emergencies) that require completely different conversation flows and data collection.

#### **2. Real-Time Emergency Detection**
- Keyword-based triggers during calls ("accident", "breakdown", "medical")
- Automatic escalation flagging in database
- Specialized emergency protocol with location prioritization

**Why**: Safety-critical situations need immediate human intervention, not just post-call analysis.

#### **3. SQLite Over External Database**
- Embedded database for zero-configuration deployment
- Automatic schema initialization and scenario seeding
- File-based persistence suitable for single-instance deployments

**Why**: Reduces complexity for administrators while maintaining full functionality. Easy to backup, migrate, or inspect.

#### **4. Mock-First Development**
- Fallback to realistic mock calls when Retell API unavailable
- Scenario-specific mock transcripts and summaries
- Enables full testing without external dependencies

**Why**: Development and testing shouldn't depend on external API availability or costs.

#### **5. Component-Based Frontend**
- Modular React components with clear separation of concerns
- Real-time UI updates through callback patterns
- Scenario selection integrated into call triggering

**Why**: Maintainable codebase that can easily expand to new scenarios or features.

## 🚀 How to Run the Project

### **Prerequisites**
- Python 3.11+
- Node.js 18+
- (Optional) OpenAI API key for AI summarization
- (Optional) Retell AI credentials for real voice calls

### **Quick Start**

#### **1. Backend Setup**
```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
# Edit .env with your API keys (optional for basic testing)

# Start backend server
uvicorn app.main:app --reload --port 8000
```

#### **2. Frontend Setup**
```bash
# Navigate to frontend (in new terminal)
cd lovable-frontend

# Install dependencies
npm install

# Create environment file
echo "VITE_API_BASE=http://localhost:8000" > .env

# Start development server
npm run dev
```

#### **3. Access Application**
- Frontend: http://localhost:8080
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### **Environment Configuration**

#### **Backend (.env)**
```env
# CORS (required)
BACKEND_CORS_ORIGINS=http://localhost:5173,http://localhost:8080

# Optional - for real AI summarization
OPENAI_API_KEY=your_openai_key_here

# Optional - for real voice calls  
RETELL_API_KEY=your_retell_key_here
RETELL_PROJECT_ID=your_project_id_here
```

#### **Frontend (.env)**
```env
VITE_API_BASE=http://localhost:8000
```

## 📋 Testing the Scenarios

### **Scenario 1: Driver Check-in**
1. Select "Driver Check-in (Dispatch)" in Call Scenario dropdown
2. Fill in driver details (e.g., Mike Thompson, +1-555-0123, Load #7891-B)
3. Click "Start Test Call"
4. Review extracted data in Call History:
   - Call Outcome: "In-Transit Update" 
   - Driver Status: "Driving"
   - Current Location: "I-10 near Indio, CA"
   - Estimated Arrival: "Tomorrow, 8:00 AM"

### **Scenario 2: Emergency Protocol**
1. Select "Emergency Protocol (Dispatch)" in Call Scenario dropdown
2. Fill in driver details (e.g., Robert Johnson, +1-555-0789, Load #EM-001)
3. Click "Start Test Call"
4. Review emergency data extraction:
   - Call Outcome: "Emergency Detected"
   - Emergency Type: "Breakdown"
   - Emergency Location: "I-95 North, Mile Marker 123"
   - Escalation Status: "Escalation Flagged"

## 🔧 API Endpoints

### **Core Endpoints**
- `GET /api/health/ping` - Health check
- `GET /api/scenarios` - List available call scenarios
- `GET /api/config` - Get agent configuration
- `PUT /api/config` - Update agent configuration

### **Call Management**
- `POST /api/calls/test` - Trigger test call with scenario
- `GET /api/calls/history` - Recent call logs
- `GET /api/calls/escalations` - Emergency calls requiring attention

### **Webhooks**
- `POST /api/webhooks/retell` - Retell AI webhook for call completion

## 🎯 Features

### **✅ Implemented**
- ✅ Scenario-based conversation templates
- ✅ Dynamic prompt injection (driver name, load number)
- ✅ Real-time emergency detection
- ✅ Structured data extraction with custom schemas
- ✅ Escalation workflow and flagging
- ✅ Professional UI with visual indicators
- ✅ Mock call system for testing
- ✅ Auto-refreshing call history

### **🔄 Production Considerations**
- **Authentication**: Add user authentication for admin access
- **Database**: Migrate to PostgreSQL for production scale
- **Monitoring**: Add call volume and success rate dashboards
- **Notifications**: Email/SMS alerts for escalated emergencies
- **Audit Logging**: Track configuration changes and user actions

## 📁 Project Structure

```
lovable-agent/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── core/           # Configuration and settings
│   │   ├── routers/        # API route handlers
│   │   ├── schemas/        # Pydantic models
│   │   ├── services/       # Business logic (AI, DB, Retell)
│   │   └── main.py         # FastAPI app entry point
│   ├── requirements.txt    # Python dependencies
│   └── .env.example       # Environment template
├── lovable-frontend/       # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/         # Page components
│   │   ├── lib/           # Utilities (API client)
│   │   └── hooks/         # Custom React hooks
│   ├── package.json       # Node dependencies
│   └── .env.example      # Environment template
└── README.md             # This file
```

## 🛠️ Development Notes

### **Adding New Scenarios**
1. Add scenario definition to `backend/app/services/local_db.py` in `_init_scenarios()`
2. Define prompt template with `{driver_name}` and `{load_number}` placeholders
3. Specify JSON schema for data extraction
4. Update frontend scenario selection if needed

### **Customizing Data Extraction**
- Modify OpenAI prompts in `backend/app/services/openai_client.py`
- Adjust JSON schemas in scenario definitions
- Update frontend display formatting in `CallHistory.tsx`

### **Emergency Detection Tuning**
- Edit keyword list in `detect_emergency_in_transcript()`
- Adjust confidence thresholds
- Customize escalation triggers in webhook handler

---

🚛 **Ready for dispatch operations!** The system provides a complete toolkit for managing AI voice agent interactions with truck drivers, from routine check-ins to emergency response protocols.
