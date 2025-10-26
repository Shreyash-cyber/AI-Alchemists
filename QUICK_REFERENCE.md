# 🚀 Quick Reference Card

## Start Application

```bash
# Terminal 1 - Backend
cd backend/app
python main.py
# Running on: http://localhost:8000

# Terminal 2 - Frontend  
cd frontend
npm run dev
# Running on: http://localhost:5174
```

## Login
- URL: http://localhost:5174
- Username: `demo_user`
- Password: `demo_pass`

---

## New Features Location

### 🔔 Notification Center
**Location:** Top-right navbar (bell icon)
- Click bell to open panel
- Badge shows high-risk unread count
- Mark as read / Mark all read

### 🌓 Dark Mode
**Location:** Profile menu (avatar icon → Dark Mode)
- Saved for 30 days in Redis
- Auto-loads on login

### 🧠 AI Progress
**Location:** Dashboard (purple gradient card)
- Shows daily improvement
- Auto-updates every minute

### 📊 Modern Analytics
**Location:** Analytics page (sidebar menu)
- Gradient metric cards
- Hover animations
- Area charts with gradients

---

## API Endpoints

```
# User Preferences
GET  /api/preferences
POST /api/preferences

# AI Progress
GET  /api/ai-progress

# Notifications
GET  /notifications/
POST /notifications/{id}/read
POST /notifications/mark-all-read

# Dashboard
GET  /dashboard/overview
GET  /system/health

# Analytics
GET  /analytics/trends
GET  /analytics/severity
GET  /analytics/summary
```

---

## Troubleshooting

### Page Blank?
1. Check browser console (F12)
2. Verify backend running (port 8000)
3. Clear cache and refresh

### Notifications Not Showing?
1. Check backend logs
2. Verify API: http://localhost:8000/notifications/
3. Refresh page

### Dark Mode Not Saving?
1. Redis optional (works without it)
2. Check backend logs
3. Re-login

---

## WebSocket Behavior

**Normal logs (ignore these):**
```
WebSocket connection opened
WebSocket connection closed
```
This is EXPECTED - connections open/close as needed.

---

## Files Changed

### Backend (New)
- `backend/app/api/preferences.py`

### Frontend (New)
- `frontend/src/components/NotificationCenter.jsx`
- `frontend/src/components/AIProgress.jsx`

### Frontend (Modified)
- `frontend/src/components/Layout.jsx`
- `frontend/src/components/Analytics.jsx`
- `frontend/src/components/MainDashboard.jsx`
- `frontend/src/components/LoginPage.jsx`
- `frontend/src/App.jsx`

---

## Key Improvements

✅ Notification panel (no popups)
✅ Dark mode in profile menu
✅ Preferences saved 30 days
✅ AI progress visible
✅ Modern Analytics UI
✅ Professional design

---

## Status: ALL WORKING ✅

Everything is functional and ready to use!
