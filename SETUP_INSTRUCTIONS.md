# 🚀 Production Setup Instructions

## Step 1: Install PostgreSQL

### Windows:
```bash
# Download from: https://www.postgresql.org/download/windows/
# Or use chocolatey:
choco install postgresql

# Start PostgreSQL service
net start postgresql-x64-14
```

### Create Database:
```bash
# Open psql
psql -U postgres

# Create database
CREATE DATABASE ai_alchemist;

# Exit
\q
```

## Step 2: Setup Database Schema

```bash
# Run the schema file
psql -U postgres -d ai_alchemist -f DATABASE_SETUP.sql
```

## Step 3: Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

## Step 4: Configure Environment

Create `backend/app/.env`:
```env
# Database
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/ai_alchemist

# Redis (optional)
REDIS_URL=redis://localhost:6379

# AI APIs (optional for demo)
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
```

## Step 5: Start Backend

```bash
cd backend/app
python main.py
```

You should see:
```
✅ Database connected
🚀 AI Alchemist MSP Security Co-Pilot starting up...
INFO: Uvicorn running on http://0.0.0.0:8000
```

## Step 6: Start Frontend

```bash
cd frontend
npm install
npm run dev
```

## Step 7: Test Log Ingestion

### Get API Key:
```sql
-- In psql
SELECT api_key FROM clients WHERE name = 'Demo Corporation';
```

### Send Test Log:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/logs/ingest",
    headers={"X-API-Key": "demo_api_key_12345"},
    json={
        "logs": [{
            "timestamp": "2024-01-01T10:30:45Z",
            "raw_log": "User john@example.com logged in from 192.168.1.1",
            "source": "application"
        }]
    }
)
print(response.json())
```

## Step 8: Verify Data

```sql
-- Check events
SELECT * FROM security_events ORDER BY created_at DESC LIMIT 10;

-- Check clients
SELECT * FROM clients;

-- Check users
SELECT email, role FROM users;
```

## Default Login

- URL: http://localhost:5174
- Email: `demo_user@demo.com`
- Password: `demo_pass`

## Troubleshooting

### Database Connection Error:
```bash
# Check PostgreSQL is running
pg_isready

# Check connection
psql -U postgres -d ai_alchemist -c "SELECT 1"
```

### Port Already in Use:
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

### Import Errors:
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. ✅ Database setup complete
2. ✅ Log ingestion working
3. ✅ Frontend connected
4. 📝 Add more clients via SQL
5. 🔌 Integrate client systems
6. 🤖 Train AI models per client
7. 📊 Monitor and optimize

## Production Checklist

- [ ] Change default passwords
- [ ] Generate secure API keys
- [ ] Set up SSL/TLS
- [ ] Configure firewall
- [ ] Set up backups
- [ ] Enable monitoring
- [ ] Configure alerts
- [ ] Document runbooks
