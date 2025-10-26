# 🚀 Quick Start Guide - UI Improvements

## Prerequisites
- Python 3.8+
- Node.js 16+
- Redis (optional, but recommended)

## Installation & Setup

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Navigate to app directory
cd app

# Start the backend server
python main.py
```

Backend will start on: **http://localhost:8000**

### 2. Frontend Setup

```bash
# Navigate to frontend directory (from root)
cd frontend

# Install dependencies (if first time)
npm install

# Start development server
npm run dev
```

Frontend will start on: **http://localhost:5174**

### 3. Access Application

Open your browser and navigate to: **http://localhost:5174**

**Demo Login Credentials:**
- Username: `demo_user`
- Password: `demo_pass`

---

## 🎯 Testing New Features

### 1. Notification Center

**Location:** Top-right navbar (bell icon)

**How to Test:**
1. Look for the bell icon with a red badge counter
2. The counter shows only high-risk (error/warning) unread notifications
3. Click the bell icon to open the notification panel
4. Scroll through notifications
5. Click the "X" on individual notifications to mark as read
6. Click "Mark all read" to clear all notifications
7. Notifications persist until you dismiss them (no more popups!)

**Expected Behavior:**
- Badge shows count of unread high-risk notifications
- Panel opens with smooth animation
- Notifications are color-coded by severity
- Timestamps show when each notification occurred
- Auto-refreshes every 30 seconds

---

### 2. Dark/Light Mode in Profile Menu

**Location:** Top-right navbar (avatar icon)

**How to Test:**
1. Click the avatar icon in the top-right corner
2. Select "Dark Mode" or "Light Mode" from the dropdown
3. Theme changes immediately
4. Refresh the page - your preference is remembered!
5. Preference is saved for 30 days in Redis

**Expected Behavior:**
- Theme toggles instantly
- Preference persists across sessions
- No dark mode toggle on login page
- No dark mode toggle in sidebar
- Smooth transition between themes

---

### 3. AI Learning Progress

**Location:** Dashboard (top-left card with gradient background)

**How to Test:**
1. Navigate to Dashboard
2. Look for the purple gradient card titled "AI Learning Progress"
3. Observe the metrics:
   - Days Learning
   - Model Accuracy
   - Threats Blocked Today
   - Response Time
   - Improvement Progress Bar
   - Events Processed
   - False Positive Reduction

**Expected Behavior:**
- Card has purple gradient background
- Shows daily improvement percentage
- Progress bar animates
- Auto-updates every minute
- All metrics are clearly visible

---

### 4. Modern Analytics UI

**Location:** Analytics page (sidebar menu)

**How to Test:**
1. Click "Analytics" in the sidebar
2. Observe the modern design:
   - Gradient metric cards at the top
   - Hover over cards to see lift animation
   - Smooth area chart with gradient fill
   - Pie chart for severity distribution
   - Bar charts for users and alert types
3. Change time range (dropdown in top-right)
4. Click refresh button to reload data

**Expected Behavior:**
- Cards have gradient backgrounds
- Hover effects work smoothly
- Charts are colorful and modern
- Typography is clean and readable
- No bulky or cluttered elements
- Responsive on all screen sizes

---

### 5. Modern Dashboard

**Location:** Dashboard (default landing page)

**How to Test:**
1. Login and view the dashboard
2. Observe the improvements:
   - AI Progress card with gradient
   - Metric cards with gradient borders
   - Hover effects on cards
   - Clean typography
   - Better spacing
   - Modern color scheme

**Expected Behavior:**
- Cards lift on hover
- Gradients are subtle and professional
- Information hierarchy is clear
- Everything is easy to read
- Looks modern and enterprise-ready

---

## 🔧 Troubleshooting

### Backend Not Starting
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill the process if needed
taskkill /PID <process_id> /F

# Restart backend
cd backend/app
python main.py
```

### Frontend Not Starting
```bash
# Clear node modules and reinstall
cd frontend
rmdir /s /q node_modules
npm install
npm run dev
```

### Redis Not Available
- The app works without Redis (uses in-memory storage)
- Preferences won't persist across server restarts without Redis
- To install Redis on Windows: https://redis.io/docs/getting-started/installation/install-redis-on-windows/

### Notifications Not Showing
1. Check browser console for errors (F12)
2. Verify backend is running on port 8000
3. Check network tab for API calls
4. Try refreshing the page

### Dark Mode Not Persisting
1. Check if Redis is running
2. Verify backend logs for preference save errors
3. Check browser console for API errors
4. Try clearing browser cache and re-login

---

## 📊 API Endpoints (New)

### User Preferences
```
GET  /api/preferences
POST /api/preferences
```

### AI Progress
```
GET  /api/ai-progress
```

### Notifications
```
GET  /notifications/
POST /notifications/{id}/read
POST /notifications/mark-all-read
```

---

## 🎨 Design System

### Colors
- **Primary:** #2196f3 (Blue)
- **Success:** #4caf50 (Green)
- **Warning:** #ff9800 (Orange)
- **Error:** #f44336 (Red)

### Typography
- **Font:** Inter
- **Headings:** Bold (700)
- **Body:** Regular (400)

### Spacing
- **Card Padding:** 16-24px
- **Grid Gap:** 24px
- **Border Radius:** 16px (cards), 10px (buttons)

---

## 📱 Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

---

## 🎯 Key Improvements Summary

✅ **No More Popup Spam** - Notifications in a panel
✅ **Persistent Preferences** - Saved for 30 days
✅ **AI Transparency** - See daily improvements
✅ **Modern Design** - Professional and clean
✅ **Better UX** - Intuitive and responsive
✅ **Enterprise Ready** - Looks professional

---

## 📞 Support

If you encounter any issues:
1. Check browser console (F12)
2. Check backend logs
3. Verify all services are running
4. Try clearing cache and re-login

---

## 🎉 Enjoy the New UI!

The application now has a modern, professional interface that showcases the AI's capabilities while providing an excellent user experience.
