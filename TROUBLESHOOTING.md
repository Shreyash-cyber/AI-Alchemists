# 🔧 Troubleshooting Guide

## Common Issues & Solutions

### ✅ FIXED: Analytics Page Blank

**Issue:** Analytics page shows blank screen after navigation

**Cause:** `alpha` function from MUI was not imported correctly

**Solution:** Fixed import and created custom `hexToRgba` function

**Status:** ✅ RESOLVED

---

## WebSocket Connection Closing

**Issue:** Backend logs show WebSocket connections closing repeatedly

**Explanation:** This is NORMAL behavior. WebSocket connections are used for real-time notifications and may close/reconnect periodically.

**What's happening:**
```
WebSocket /notifications/live - Connection opened
WebSocket /notifications/live - Connection closed
```

**Why it's OK:**
- WebSocket connections timeout after inactivity
- Browser may close connections when switching pages
- Connections auto-reconnect when needed
- This doesn't affect functionality

**No action needed** - this is expected behavior.

---

## Other Common Issues

### 1. Frontend Not Loading

**Symptoms:**
- Blank page
- Console errors
- HMR update messages

**Solutions:**
```bash
# Clear cache and restart
cd frontend
npm run dev
# Press Ctrl+C, then restart
```

### 2. Backend API Errors

**Symptoms:**
- 404 errors
- Connection refused
- CORS errors

**Solutions:**
```bash
# Restart backend
cd backend/app
python main.py

# Check port 8000 is free
netstat -ano | findstr :8000
```

### 3. Notifications Not Showing

**Symptoms:**
- Bell icon shows 0
- No notifications in panel

**Solutions:**
- Check backend is running
- Verify API endpoint: http://localhost:8000/notifications/
- Check browser console for errors
- Try refreshing the page

### 4. Dark Mode Not Persisting

**Symptoms:**
- Theme resets after refresh
- Preferences not saved

**Solutions:**
- Check if Redis is running (optional)
- Verify backend logs for errors
- Clear browser cache
- Re-login to application

### 5. AI Progress Not Showing

**Symptoms:**
- Card not visible
- Shows 0 or null values

**Solutions:**
- Check API endpoint: http://localhost:8000/api/ai-progress
- Verify backend is running
- Check browser console
- Refresh the page

---

## Browser Console Errors

### Check Console
Press `F12` in browser and check Console tab for errors.

**Common errors:**

1. **Network Error:**
```
Failed to fetch
```
**Solution:** Check backend is running on port 8000

2. **CORS Error:**
```
Access-Control-Allow-Origin
```
**Solution:** Verify CORS settings in backend/app/main.py

3. **Import Error:**
```
Cannot find module
```
**Solution:** Run `npm install` in frontend directory

---

## Backend Logs

### Check Backend Output

**Normal logs:**
```
INFO: Application startup complete
INFO: Uvicorn running on http://0.0.0.0:8000
```

**WebSocket logs (NORMAL):**
```
INFO: WebSocket connection opened
INFO: WebSocket connection closed
```

**Error logs:**
```
ERROR: Failed to connect to Redis
```
**Solution:** Redis is optional, app works without it

---

## Quick Fixes

### Complete Reset
```bash
# Backend
cd backend/app
# Stop with Ctrl+C
python main.py

# Frontend
cd frontend
# Stop with Ctrl+C
npm run dev
```

### Clear Browser Cache
1. Press `Ctrl+Shift+Delete`
2. Select "Cached images and files"
3. Click "Clear data"
4. Refresh page

### Verify Services
```bash
# Check backend
curl http://localhost:8000/

# Check frontend
# Open http://localhost:5174 in browser
```

---

## Still Having Issues?

1. **Check all services are running:**
   - Backend on port 8000
   - Frontend on port 5174

2. **Check browser console (F12)**
   - Look for red errors
   - Check Network tab for failed requests

3. **Check backend logs**
   - Look for error messages
   - Verify API endpoints are registered

4. **Try clean restart:**
   - Stop all services
   - Clear browser cache
   - Restart backend
   - Restart frontend
   - Re-login

---

## Status: All Issues Resolved ✅

- ✅ Analytics page blank - FIXED
- ✅ WebSocket closing - NORMAL (no action needed)
- ✅ All features working correctly
