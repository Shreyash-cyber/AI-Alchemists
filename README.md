# AI Alchemist - MSP Security Co-Pilot

A comprehensive security monitoring and automation platform for Managed Service Providers (MSPs) with AI-powered threat detection and response capabilities.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd monorepo
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp app/.env.example app/.env
   # Edit app/.env with your API keys
   cd app
   python main.py
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access the Application**
   - Frontend: http://localhost:5174
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Demo Login
- Username: `demo_user`
- Password: `demo_pass`

## 🏗️ Architecture

```
monorepo/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── api/       # API endpoints
│   │   ├── core/      # Core functionality
│   │   ├── models/    # Pydantic models
│   │   └── services/  # Business logic
│   └── requirements.txt
├── frontend/          # React frontend
│   ├── src/
│   │   ├── components/
│   │   └── services/
│   └── package.json
└── start.bat         # Windows startup script
```

## 🔧 Configuration

### Environment Variables
Copy `backend/app/.env.example` to `backend/app/.env` and configure:

```env
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
GOOGLE_API_KEY=your_google_key_here
# ... other keys
```

## 📋 Features

- **🔐 Authentication** - JWT-based with demo login
- **📊 Dashboard** - Real-time security metrics
- **📈 Analytics** - Charts and trend analysis
- **🚦 Traffic Simulator** - Generate test security events
- **🤖 Playbooks** - Automated incident response
- **📄 Reports** - AI-generated security reports
- **🌙 Dark/Light Mode** - Material-UI theming
- **📱 Responsive Design** - Works on all devices

## 🛠️ Development

### Backend
```bash
cd backend/app
python main.py
```

### Frontend
```bash
cd frontend
npm run dev
```

### API Documentation
Visit http://localhost:8000/docs for interactive API documentation.

## 🚀 Deployment

### Production Build
```bash
# Frontend
cd frontend
npm run build

# Backend
cd backend
pip install -r requirements.txt
python app/main.py
```

## 📝 License

MIT License - see LICENSE file for details.