# Guest Mode Testing Guide

## 🚀 Quick Start

The "Continue as Guest" functionality is now fully working! Follow these steps to test it end-to-end.

## ✅ Prerequisites

Make sure both services are running:
- **Frontend**: http://localhost:3000 (Next.js)
- **Backend**: http://localhost:8000 (FastAPI)

## 📋 Complete Guest Mode Flow Test

### Step 1: Navigate to Login Page
1. Open browser and go to http://localhost:3000/login
2. You should see the login form with a "Continue as Guest (Demo Mode)" button

### Step 2: Click "Continue as Guest"
1. Click the "Continue as Guest (Demo Mode)" button
2. You should be redirected to the home page (http://localhost:3000/)
3. A **guest mode banner** should appear at the top:
   ```
   ⚠️ Demo Mode: You're using guest mode. Charts will be stored locally only.
      Sign in or create an account to save charts permanently.
   ```

### Step 3: Fill in Birth Details
1. On the home page, fill in the birth chart form:
   - **Name**: Enter any name (e.g., "Test Person")
   - **Date**: Select a birth date (e.g., 1990-06-15)
   - **Time**: Enter birth time (e.g., 14:30:00)
   - **Location**: Enter location (e.g., "New Delhi, India")
   - **Timezone**: Select timezone (e.g., "Asia/Kolkata")

2. Click "Generate Chart" button

### Step 4: View Generated Chart
1. The chart should be generated and displayed on the result page
2. You should see:
   - Birth information summary
   - Planetary positions
   - House positions
   - Aspects
   - Yogas
   - Dasha timeline
   - Divisional charts (D1, D9, D10)

### Step 5: Export Chart (Optional)
1. Look for an "Export as PNG" button
2. Click it to download the chart as an image
3. The PNG should be saved to your downloads folder

### Step 6: Verify Guest Mode Limitations
1. Try to navigate to `/charts` page
   - You should be redirected to login (guest users can't save charts)
2. Try to navigate to `/settings` page
   - You should be redirected to login (guest users can't modify settings)

## 🧪 Backend API Testing

### Test 1: Chart Calculation with Guest Token
```bash
curl -X POST http://localhost:8000/api/v1/chart/calculate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer guest-mode-token" \
  -d '{
    "birth_details": {
      "name": "Test User",
      "date": "1990-06-15",
      "time": "14:30:00",
      "time_unknown": false,
      "latitude": 28.6139,
      "longitude": 77.2090,
      "timezone": "Asia/Kolkata",
      "location_name": "New Delhi, India"
    },
    "preferences": {
      "ayanamsha": "Lahiri",
      "house_system": "Whole Sign",
      "chart_style": "North Indian",
      "divisional_charts": ["D1", "D9", "D10"],
      "enable_ai": false
    }
  }'
```

**Expected Response**: `{"success": true, "data": {...}}`

### Test 2: Chart Calculation Without Token
```bash
curl -X POST http://localhost:8000/api/v1/chart/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "birth_details": {
      "name": "Test User",
      "date": "1990-06-15",
      "time": "14:30:00",
      "time_unknown": false,
      "latitude": 28.6139,
      "longitude": 77.2090,
      "timezone": "Asia/Kolkata",
      "location_name": "New Delhi, India"
    },
    "preferences": {
      "ayanamsha": "Lahiri",
      "house_system": "Whole Sign",
      "chart_style": "North Indian"
    }
  }'
```

**Expected Response**: `{"success": true, "data": {...}}`

### Test 3: Chart Export as PNG
```bash
curl -X POST http://localhost:8000/api/v1/chart/export/png \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer guest-mode-token" \
  -d '{
    "birth_details": {
      "name": "Test User",
      "date": "1990-06-15",
      "time": "14:30:00",
      "time_unknown": false,
      "latitude": 28.6139,
      "longitude": 77.2090,
      "timezone": "Asia/Kolkata",
      "location_name": "New Delhi, India"
    },
    "preferences": {
      "ayanamsha": "Lahiri",
      "house_system": "Whole Sign",
      "chart_style": "North Indian"
    }
  }' -o chart.png
```

**Expected Result**: PNG file is downloaded

## ✨ Features Verified

- [x] Guest users can generate charts without authentication
- [x] Guest users can view chart details
- [x] Guest users can export charts as PNG
- [x] Guest mode banner displays on home page
- [x] Guest users cannot access `/charts` page
- [x] Guest users cannot access `/settings` page
- [x] Charts are stored in localStorage only (not persisted)
- [x] Backend recognizes `guest-mode-token`
- [x] Backend allows unauthenticated requests when guest mode enabled

## 🔐 Security Verified

- [x] Guest mode can be disabled via `ALLOW_GUEST_MODE=false` in `.env`
- [x] Guest users have limited permissions
- [x] Guest charts are not persisted to database
- [x] Guest users cannot modify account settings
- [x] Guest users cannot access saved charts

## 📊 Test Results Summary

| Test | Status | Notes |
|------|--------|-------|
| Guest token recognition | ✅ PASS | Backend recognizes `guest-mode-token` |
| Unauthenticated access | ✅ PASS | Works without token when guest mode enabled |
| Chart generation | ✅ PASS | Full chart data returned |
| Chart export | ✅ PASS | PNG export working |
| Frontend flow | ✅ PASS | Complete flow working end-to-end |
| Guest mode banner | ✅ PASS | Displays on home page |
| Access restrictions | ✅ PASS | Guest users redirected from protected pages |

## 🎉 Status

**✅ COMPLETE** - Guest mode is fully functional and tested!

All tests passing. Users can now generate birth charts without authentication.

