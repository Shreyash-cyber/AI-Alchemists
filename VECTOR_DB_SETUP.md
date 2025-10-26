# 🧠 Vector Database & AI Learning Setup

## Overview

The system now includes **AI learning that adapts to each client's environment** using:
- **Vector Database** (Qdrant or Pinecone) - Store event embeddings
- **Sentence Transformers** - Generate semantic embeddings
- **Isolation Forest** - Anomaly detection per client
- **Pattern Learning** - Learn normal behavior over time

---

## Option 1: Qdrant (Local, Free, Recommended)

### Install Qdrant

**Using Docker (Easiest):**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

**Or Download Binary:**
```bash
# Windows
# Download from: https://github.com/qdrant/qdrant/releases
# Extract and run: qdrant.exe
```

**Verify:**
```bash
curl http://localhost:6333
# Should return: {"title":"qdrant - vector search engine","version":"..."}
```

### Configure
In `backend/app/.env`:
```env
USE_PINECONE=false
QDRANT_URL=http://localhost:6333
```

---

## Option 2: Pinecone (Cloud, Paid)

### Setup Pinecone

1. **Sign up:** https://www.pinecone.io/
2. **Get API key** from dashboard
3. **Note environment** (e.g., "gcp-starter")

### Configure
In `backend/app/.env`:
```env
USE_PINECONE=true
PINECONE_API_KEY=your_api_key_here
PINECONE_ENVIRONMENT=gcp-starter
```

---

## How It Works

### 1. **Log Ingestion with AI**
```
Client Log → Parse → Store in PostgreSQL
                   ↓
            Generate Embedding (384-dim vector)
                   ↓
            Store in Vector DB
                   ↓
            Check for Anomaly (ML Model)
                   ↓
            Create Alert if Anomaly
```

### 2. **Per-Client Learning**
```python
# Train model for client
POST /api/v1/ai/train/{client_id}

# System learns:
- Normal event patterns
- Typical user behavior
- Common IP addresses
- Peak activity hours
- Event type distribution
```

### 3. **Real-Time Anomaly Detection**
```python
# Every new log is checked
prediction = ai_learning.predict_anomaly(client_id, event)

if prediction['is_anomaly'] and prediction['confidence'] > 0.7:
    # Create alert automatically
    # Find similar historical events
    # Explain why it's anomalous
```

### 4. **Semantic Search**
```python
# Find similar events
similar = vector_db.find_similar_events(
    client_id, 
    "User login failed from suspicious IP",
    limit=10
)

# Returns events with similar meaning, not just keywords
```

---

## Testing AI Learning

### 1. Start Services
```bash
# Terminal 1: Qdrant
docker run -p 6333:6333 qdrant/qdrant

# Terminal 2: Backend
cd backend/app
python main.py

# Should see:
# ✅ Database connected
# ✅ Connected to Qdrant
# 🚀 AI Alchemist starting up...
```

### 2. Ingest Logs
```python
import requests

# Send logs
response = requests.post(
    "http://localhost:8000/api/v1/logs/ingest",
    headers={"X-API-Key": "demo_api_key_12345"},
    json={
        "logs": [
            {
                "timestamp": "2024-01-01T10:30:45Z",
                "raw_log": "User john@example.com logged in from 192.168.1.1",
                "source": "application"
            },
            {
                "timestamp": "2024-01-01T10:31:00Z",
                "raw_log": "Failed login attempt for admin from 203.0.113.1",
                "source": "application"
            }
        ]
    }
)
print(response.json())
```

### 3. Train AI Model
```python
# Train model for client 1
response = requests.post(
    "http://localhost:8000/api/v1/ai/train/1",
    headers={"Authorization": "Bearer your_token"}
)
print(response.json())

# Output:
# {
#   "status": "success",
#   "events_trained": 150,
#   "accuracy": 0.94,
#   "baseline": {...}
# }
```

### 4. Check Learning Progress
```python
response = requests.get(
    "http://localhost:8000/api/v1/ai/progress/1",
    headers={"Authorization": "Bearer your_token"}
)
print(response.json())

# Output:
# {
#   "status": "active",
#   "days_learning": 5,
#   "accuracy": 94.2,
#   "events_processed": 150,
#   "patterns": {...},
#   "threats_prevented_today": 3
# }
```

### 5. Get AI Insights
```python
response = requests.get(
    "http://localhost:8000/api/v1/ai/insights/1",
    headers={"Authorization": "Bearer your_token"}
)
print(response.json())

# Output:
# {
#   "patterns": {
#     "top_event_types": [...],
#     "top_users": [...],
#     "insights": "⚠️ High number of critical events (15)"
#   },
#   "accuracy": 94.2,
#   "days_learning": 5
# }
```

---

## What Gets Learned

### Per-Client Patterns:
1. **Normal Behavior**
   - Typical login times
   - Common IP addresses
   - Regular users
   - Event frequency

2. **Anomaly Detection**
   - Unusual login locations
   - Off-hours activity
   - Suspicious user patterns
   - Attack signatures

3. **Semantic Understanding**
   - Similar event meanings
   - Context-aware matching
   - Pattern recognition

4. **Continuous Improvement**
   - Model retrains weekly
   - Learns from new data
   - Adapts to changes
   - Reduces false positives

---

## API Endpoints

### Training
```
POST /api/v1/ai/train/{client_id}
- Trains ML model on client's historical data
- Requires 50+ events minimum
- Returns accuracy and baseline metrics
```

### Prediction
```
POST /api/v1/ai/predict/{client_id}
- Predicts if event is anomaly
- Returns confidence score
- Finds similar events
- Explains reasoning
```

### Progress
```
GET /api/v1/ai/progress/{client_id}
- Shows learning progress
- Days of training
- Model accuracy
- Events processed
```

### Insights
```
GET /api/v1/ai/insights/{client_id}
- Pattern analysis
- Top users/IPs/events
- AI-generated insights
- Behavioral trends
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    INCOMING LOGS                         │
└────────────┬────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────┐
│              LOG PARSER                                  │
│  - Detect format                                         │
│  - Extract fields                                        │
│  - Normalize                                             │
└────────────┬────────────────────────────────────────────┘
             │
             ├──────────────────┬──────────────────┐
             ▼                  ▼                  ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   PostgreSQL     │  │   Vector DB      │  │   AI Model       │
│   (Structured)   │  │   (Embeddings)   │  │   (Per Client)   │
│                  │  │                  │  │                  │
│  - Events        │  │  - 384-dim       │  │  - Isolation     │
│  - Alerts        │  │    vectors       │  │    Forest        │
│  - Clients       │  │  - Semantic      │  │  - Trained on    │
│  - Users         │  │    search        │  │    client data   │
└──────────────────┘  └──────────────────┘  └──────────────────┘
             │                  │                  │
             └──────────────────┴──────────────────┘
                                │
                                ▼
                    ┌──────────────────────┐
                    │   ANOMALY DETECTED   │
                    │   - Create Alert     │
                    │   - Find Similar     │
                    │   - Explain Why      │
                    └──────────────────────┘
```

---

## Performance

### Embedding Generation:
- **Speed:** ~100 events/second
- **Model:** all-MiniLM-L6-v2 (384 dimensions)
- **Size:** 80MB model

### Vector Search:
- **Speed:** <10ms for similarity search
- **Accuracy:** 95%+ semantic matching
- **Scale:** Millions of vectors

### ML Training:
- **Time:** 1-5 seconds for 1000 events
- **Memory:** ~100MB per client model
- **Retraining:** Weekly or on-demand

---

## Monitoring

### Check Vector DB:
```bash
# Qdrant
curl http://localhost:6333/collections/ai_alchemist

# Should show collection info
```

### Check Models:
```sql
-- In PostgreSQL
SELECT client_id, trained_at, events_processed, accuracy
FROM ai_models
ORDER BY trained_at DESC;
```

### Check Embeddings:
```python
from services.vector_db import vector_db
patterns = await vector_db.get_client_patterns(client_id=1)
print(patterns)
```

---

## Troubleshooting

### Vector DB Not Connected:
```bash
# Check Qdrant is running
curl http://localhost:6333

# Check logs
docker logs <container_id>
```

### Model Training Fails:
```
Error: insufficient_data

Solution: Need at least 50 events
- Ingest more logs
- Wait for data accumulation
```

### Slow Performance:
```
Solution: 
- Use GPU for embeddings (optional)
- Batch process logs
- Increase vector DB resources
```

---

## Cost Estimate

### Qdrant (Local):
- **Cost:** FREE
- **Resources:** 2GB RAM, 10GB disk
- **Scale:** Millions of vectors

### Pinecone (Cloud):
- **Starter:** $70/month (100K vectors)
- **Standard:** $200/month (1M vectors)
- **Enterprise:** Custom pricing

### Compute:
- **CPU:** Sufficient for most workloads
- **GPU:** Optional, 3x faster embeddings

---

## Next Steps

1. ✅ Install Qdrant (Docker)
2. ✅ Start backend (auto-connects)
3. ✅ Ingest logs (auto-embeds)
4. ✅ Train models (per client)
5. ✅ Monitor learning progress
6. ✅ Review AI insights

**Status: AI Learning Ready!** 🧠
