# Guest Mode Testing Checklist - Comprehensive

## 📋 Overview
This checklist provides step-by-step verification of all guest mode functionality. Each test includes exact steps, expected results, and verification methods.

---

## SECTION 1: FRONTEND USER FLOW TESTS

### Test 1.1: Login Page - Guest Mode Button Visibility
**What to Test**: Guest mode button is visible and properly labeled on login page

**Steps**:
1. Navigate to http://localhost:3000/login
2. Look for the "Continue as Guest (Demo Mode)" button
3. Verify button is positioned below the login form
4. Verify button is styled as secondary variant (different from Sign In button)

**Expected Result**:
- Button is visible and clickable
- Button text reads "Continue as Guest (Demo Mode)"
- Button is styled differently from the primary "Sign In" button
- Button is responsive on mobile devices

**Verification**:
- [ ] Button visible on desktop
- [ ] Button visible on mobile (test with browser dev tools)
- [ ] Button text is correct
- [ ] Button styling is distinct from Sign In button

---

### Test 1.2: Click Guest Mode Button - Redirect to Home
**What to Test**: Clicking guest button redirects to home page

**Steps**:
1. Navigate to http://localhost:3000/login
2. Click "Continue as Guest (Demo Mode)" button
3. Wait for page to load
4. Observe URL and page content

**Expected Result**:
- URL changes to http://localhost:3000/
- Home page loads successfully
- No error messages appear
- Page displays birth chart form

**Verification**:
- [ ] URL is http://localhost:3000/
- [ ] No error messages visible
- [ ] Birth chart form is displayed
- [ ] Page loads within 2 seconds

---

### Test 1.3: Guest Mode Banner Display
**What to Test**: Guest mode banner appears on home page

**Steps**:
1. Complete Test 1.2 (redirect to home as guest)
2. Look at the top of the page below navigation
3. Observe banner content and styling

**Expected Result**:
- Amber/yellow banner appears at top of page
- Banner contains warning icon
- Banner text reads: "Demo Mode: You're using guest mode. Charts will be stored locally only."
- Banner includes link to sign in/create account
- Banner is visible on both desktop and mobile

**Verification**:
- [ ] Banner is visible
- [ ] Banner has amber background color
- [ ] Warning icon is displayed
- [ ] Text content is correct
- [ ] Sign in link is present and clickable
- [ ] Banner is responsive on mobile

---

### Test 1.4: Fill Birth Details Form
**What to Test**: Birth details form accepts input in guest mode

**Steps**:
1. On home page (after guest login), scroll to birth details form
2. Fill in the following:
   - Name: "Test Guest User"
   - Date: "1990-06-15"
   - Time: "14:30"
   - Location: "New Delhi, India"
   - Timezone: "Asia/Kolkata"
3. Verify all fields accept input

**Expected Result**:
- All form fields accept input
- No validation errors appear while typing
- Form is fully functional
- Date picker works correctly
- Location autocomplete works

**Verification**:
- [ ] Name field accepts text
- [ ] Date field accepts date
- [ ] Time field accepts time
- [ ] Location field accepts text
- [ ] Timezone dropdown works
- [ ] No error messages appear

---

### Test 1.5: Generate Chart as Guest
**What to Test**: Chart generation works for guest users

**Steps**:
1. Complete Test 1.4 (fill birth details)
2. Click "Generate Chart" button
3. Wait for chart to generate (may take 5-10 seconds)
4. Observe result page

**Expected Result**:
- Loading spinner appears while generating
- Chart is generated successfully
- Redirected to chart result page (URL: http://localhost:3000/chart/result)
- Chart data is displayed
- No authentication errors appear

**Verification**:
- [ ] Loading spinner appears
- [ ] Chart generates without errors
- [ ] Redirected to result page
- [ ] Chart data displays (planets, houses, etc.)
- [ ] No "401 Unauthorized" errors
- [ ] Generation completes within 15 seconds

---

### Test 1.6: View Chart Details as Guest
**What to Test**: All chart tabs and data are accessible to guest users

**Steps**:
1. On chart result page (after Test 1.5)
2. Verify the following tabs are visible:
   - Overview
   - Planets
   - Houses
   - Aspects
   - Yogas
   - Dasha
   - Divisional Charts
3. Click each tab and verify content loads

**Expected Result**:
- All tabs are visible and clickable
- Each tab displays relevant chart data
- No authentication errors
- Data loads quickly (< 1 second per tab)
- Tabs are responsive on mobile

**Verification**:
- [ ] Overview tab displays birth info
- [ ] Planets tab shows planetary positions
- [ ] Houses tab shows house positions
- [ ] Aspects tab shows planetary aspects
- [ ] Yogas tab shows detected yogas
- [ ] Dasha tab shows dasha timeline
- [ ] Divisional Charts tab shows D1, D9, D10

---

### Test 1.7: Export Chart as PNG
**What to Test**: Guest users can export charts as PNG

**Steps**:
1. On chart result page
2. Look for export button (usually in FAB or menu)
3. Click "Export as PNG" option
4. Wait for download to complete
5. Verify PNG file is downloaded

**Expected Result**:
- Export button is visible and clickable
- PNG file is downloaded successfully
- File name includes chart details
- File size is reasonable (> 10KB)
- PNG can be opened in image viewer

**Verification**:
- [ ] Export button is visible
- [ ] PNG file downloads
- [ ] File is not empty (> 10KB)
- [ ] File can be opened
- [ ] Chart is visible in PNG

---

### Test 1.8: Guest Mode Banner - Sign In Link
**What to Test**: Sign in link in guest mode banner works

**Steps**:
1. On home page as guest user
2. Click "Sign in or create an account" link in guest mode banner
3. Observe page change

**Expected Result**:
- Redirected to login page
- URL changes to http://localhost:3000/login
- Login form is displayed
- Guest session is cleared

**Verification**:
- [ ] Redirected to login page
- [ ] URL is correct
- [ ] Login form is visible
- [ ] Guest token is cleared from localStorage

---

## SECTION 2: BACKEND API TESTS

### Test 2.1: Chart Calculation with Guest Token
**What to Test**: Backend accepts guest-mode-token for chart calculation

**Command**:
```bash
curl -X POST http://localhost:8000/api/v1/chart/calculate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer guest-mode-token" \
  -d '{
    "birth_details": {
      "name": "Test Guest",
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

**Expected Response**:
```json
{
  "success": true,
  "data": {
    "birth_info": {...},
    "planets": [...],
    "houses": [...],
    "aspects": [...],
    "yogas": [...],
    "dasha_timeline": {...}
  }
}
```

**Verification**:
- [ ] HTTP Status: 200 OK
- [ ] Response contains "success": true
- [ ] Response contains "data" object
- [ ] Data includes planets array
- [ ] Data includes houses array
- [ ] Data includes dasha_timeline
- [ ] No error messages in response

---

### Test 2.2: Chart Calculation Without Token (Guest Mode Enabled)
**What to Test**: Backend allows unauthenticated requests when guest mode is enabled

**Command**:
```bash
curl -X POST http://localhost:8000/api/v1/chart/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "birth_details": {
      "name": "Test Guest 2",
      "date": "1985-03-20",
      "time": "10:15:00",
      "time_unknown": false,
      "latitude": 19.0760,
      "longitude": 72.8777,
      "timezone": "Asia/Kolkata",
      "location_name": "Mumbai, India"
    },
    "preferences": {
      "ayanamsha": "Lahiri",
      "house_system": "Whole Sign",
      "chart_style": "North Indian"
    }
  }'
```

**Expected Response**:
- HTTP Status: 200 OK
- Response contains "success": true
- Full chart data is returned

**Verification**:
- [ ] HTTP Status: 200 OK
- [ ] No 401 Unauthorized error
- [ ] Chart data is returned
- [ ] Response is valid JSON

---

### Test 2.3: Chart Export as PNG with Guest Token
**What to Test**: PNG export works with guest token

**Command**:
```bash
curl -X POST http://localhost:8000/api/v1/chart/export/png \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer guest-mode-token" \
  -d '{
    "birth_details": {
      "name": "Test Guest",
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
  }' -o test_chart.png
```

**Expected Response**:
- HTTP Status: 200 OK
- PNG file is returned (binary data)
- File size > 10KB

**Verification**:
- [ ] HTTP Status: 200 OK
- [ ] PNG file is created
- [ ] File size > 10KB
- [ ] File can be opened in image viewer

---

### Test 2.4: Invalid Guest Token Handling
**What to Test**: Backend rejects invalid tokens

**Command**:
```bash
curl -X POST http://localhost:8000/api/v1/chart/calculate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer invalid-token-12345" \
  -d '{
    "birth_details": {
      "name": "Test",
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

**Expected Response**:
- HTTP Status: 401 Unauthorized
- Error message about invalid token

**Verification**:
- [ ] HTTP Status: 401 Unauthorized
- [ ] Error message is returned
- [ ] No chart data is returned

---

## SECTION 3: GUEST MODE FEATURES

### Test 3.1: Features Available to Guest Users
**What to Test**: Verify which features work in guest mode

| Feature | Should Work | Test Method |
|---------|------------|------------|
| Generate Chart | ✅ Yes | Test 1.5 |
| View Chart Details | ✅ Yes | Test 1.6 |
| Export as PNG | ✅ Yes | Test 1.7 |
| View Planets | ✅ Yes | Test 1.6 |
| View Houses | ✅ Yes | Test 1.6 |
| View Aspects | ✅ Yes | Test 1.6 |
| View Yogas | ✅ Yes | Test 1.6 |
| View Dasha | ✅ Yes | Test 1.6 |
| View Divisional Charts | ✅ Yes | Test 1.6 |

**Verification**:
- [ ] All features marked "Yes" are working
- [ ] No unexpected errors appear

---

### Test 3.2: Features Restricted for Guest Users
**What to Test**: Verify which features are NOT available to guest users

| Feature | Should NOT Work | Test Method |
|---------|-----------------|------------|
| Save Chart | ❌ No | Try to save |
| Access /charts | ❌ No | Navigate to /charts |
| Access /settings | ❌ No | Navigate to /settings |
| Modify Profile | ❌ No | Try to access settings |
| Change Password | ❌ No | Try to access settings |

**Verification**:
- [ ] Save chart button is disabled or hidden
- [ ] /charts redirects to login
- [ ] /settings redirects to login
- [ ] No profile modification options available

---

## SECTION 4: VISUAL VERIFICATION POINTS

### Test 4.1: Guest Mode Banner Styling
**What to Test**: Guest mode banner has correct visual styling

**Steps**:
1. On home page as guest user
2. Observe banner styling

**Expected Result**:
- Background color: Amber/yellow (#FEF3C7 or similar)
- Text color: Dark amber (#92400E or similar)
- Border: Amber color
- Icon: Warning/alert icon
- Responsive: Full width on mobile, contained on desktop

**Verification**:
- [ ] Banner background is amber
- [ ] Text is readable
- [ ] Icon is visible
- [ ] Banner is responsive

---

### Test 4.2: Navigation Bar - Guest User Display
**What to Test**: Navigation bar shows guest user info

**Steps**:
1. On home page as guest user
2. Look at navigation bar (top of page)
3. Check for user profile/menu

**Expected Result**:
- User menu shows "Guest" or "guest@demo.local"
- Profile dropdown is accessible
- Logout option is available

**Verification**:
- [ ] User name/email displayed
- [ ] Profile menu is clickable
- [ ] Logout option is visible

---

### Test 4.3: Chart Result Page - Guest User View
**What to Test**: Chart result page displays correctly for guest users

**Steps**:
1. Generate chart as guest (Test 1.5)
2. Observe chart result page layout

**Expected Result**:
- All tabs are visible
- Chart data is displayed
- Export button is visible
- No "Save Chart" button (or it's disabled)
- Page is responsive on mobile

**Verification**:
- [ ] All tabs visible
- [ ] Chart data displayed
- [ ] Export button visible
- [ ] No save button or disabled
- [ ] Responsive on mobile

---

## SECTION 5: DATA PERSISTENCE TESTS

### Test 5.1: Guest Charts in localStorage
**What to Test**: Guest charts are stored in localStorage, not database

**Steps**:
1. Generate chart as guest (Test 1.5)
2. Open browser DevTools (F12)
3. Go to Application > Local Storage
4. Look for "currentChart" and "chartRequest" keys

**Expected Result**:
- "currentChart" key exists in localStorage
- "chartRequest" key exists in localStorage
- Both contain valid JSON data
- Data persists across page refreshes
- Data is cleared when user logs out

**Verification**:
- [ ] currentChart key exists
- [ ] chartRequest key exists
- [ ] Both contain valid JSON
- [ ] Data persists on refresh
- [ ] Data cleared on logout

---

### Test 5.2: Guest Charts NOT in Database
**What to Test**: Guest charts are not persisted to database

**Steps**:
1. Generate chart as guest (Test 1.5)
2. Check database for chart records
3. Query: `SELECT * FROM birth_charts WHERE user_id = 'guest-demo-user';`

**Expected Result**:
- No records found for guest user
- Database remains empty for guest charts
- Only authenticated users' charts are saved

**Verification**:
- [ ] No guest charts in database
- [ ] Database query returns 0 rows
- [ ] Only authenticated users' charts saved

---

### Test 5.3: localStorage Cleared on Logout
**What to Test**: localStorage is cleared when guest user logs out

**Steps**:
1. Generate chart as guest
2. Click logout (from profile menu)
3. Open DevTools > Application > Local Storage
4. Check for guest token and chart data

**Expected Result**:
- "guest-mode-token" is removed
- "currentChart" is removed
- "chartRequest" is removed
- User info is cleared
- Redirected to login page

**Verification**:
- [ ] Guest token removed
- [ ] Chart data removed
- [ ] User info cleared
- [ ] Redirected to login

---

## SECTION 6: SECURITY TESTS

### Test 6.1: Guest Users Cannot Access /charts
**What to Test**: Guest users are redirected from /charts page

**Steps**:
1. As guest user, navigate to http://localhost:3000/charts
2. Observe page behavior

**Expected Result**:
- Redirected to login page
- URL changes to http://localhost:3000/login
- Message indicates authentication required

**Verification**:
- [ ] Redirected to login
- [ ] URL is /login
- [ ] No chart list displayed

---

### Test 6.2: Guest Users Cannot Access /settings
**What to Test**: Guest users are redirected from /settings page

**Steps**:
1. As guest user, navigate to http://localhost:3000/settings
2. Observe page behavior

**Expected Result**:
- Redirected to login page
- URL changes to http://localhost:3000/login
- Settings form is not displayed

**Verification**:
- [ ] Redirected to login
- [ ] URL is /login
- [ ] No settings form displayed

---

### Test 6.3: Guest Mode Can Be Disabled
**What to Test**: Guest mode can be disabled via environment variable

**Steps**:
1. In backend `.env`, set `ALLOW_GUEST_MODE=false`
2. Restart backend server
3. Try to access chart endpoint without token

**Expected Result**:
- Chart calculation fails with 401 Unauthorized
- Error message: "Authentication required"
- Guest mode is disabled

**Verification**:
- [ ] HTTP Status: 401 Unauthorized
- [ ] Error message returned
- [ ] Guest mode disabled

---

### Test 6.4: Guest Token Cannot Access Protected Endpoints
**What to Test**: Guest token cannot access admin/corporate endpoints

**Command**:
```bash
curl -X GET http://localhost:8000/api/v1/organizations \
  -H "Authorization: Bearer guest-mode-token"
```

**Expected Response**:
- HTTP Status: 403 Forbidden
- Error message about insufficient permissions

**Verification**:
- [ ] HTTP Status: 403 Forbidden
- [ ] Error message returned
- [ ] No data returned

---

## SECTION 7: EXPECTED OUTPUTS

### Output 7.1: Successful Chart Generation Response
```json
{
  "success": true,
  "data": {
    "birth_info": {
      "name": "Test Guest",
      "date": "1990-06-15",
      "time": "14:30:00",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "timezone": "Asia/Kolkata",
      "location_name": "New Delhi, India"
    },
    "ascendant": 250.5778666350917,
    "ascendant_sign": "Sagittarius",
    "planets": [
      {
        "name": "Sun",
        "tropical_longitude": 84.22905617109924,
        "sidereal_longitude": 60.50531633238492,
        "sign": "Gemini",
        "degree_in_sign": 0.5053163323849219,
        "nakshatra": "Mrigashira",
        "pada": 3,
        "house": 7,
        "retrograde": false,
        "speed": 0.9550913053510206
      }
    ],
    "houses": [...],
    "aspects": [...],
    "yogas": [...],
    "dasha_timeline": {...},
    "divisional_charts": {...}
  }
}
```

---

### Output 7.2: Guest Mode Banner HTML
```html
<div class="bg-amber-50 dark:bg-amber-900/20 border-b border-amber-200 dark:border-amber-800">
  <div class="container mx-auto px-4 py-4 flex items-center gap-3">
    <AlertCircle class="w-5 h-5 text-amber-600 dark:text-amber-400 flex-shrink-0" />
    <div class="flex-1">
      <p class="text-sm text-amber-800 dark:text-amber-200">
        <strong>Demo Mode:</strong> You're using guest mode. Charts will be stored locally only.
        <a href="/login" class="underline font-semibold hover:no-underline cursor-pointer">
          Sign in or create an account
        </a>
        to save charts permanently.
      </p>
    </div>
  </div>
</div>
```

---

### Output 7.3: localStorage Content (Guest User)
```javascript
// After guest login and chart generation
localStorage = {
  "guest-mode-token": "guest-mode-token",
  "user-info": {
    "id": "guest-demo-user",
    "email": "guest@demo.local",
    "username": "guest",
    "role": "individual"
  },
  "currentChart": {
    "birth_info": {...},
    "planets": [...],
    "houses": [...],
    ...
  },
  "chartRequest": {
    "birth_details": {...},
    "preferences": {...}
  }
}
```

---

## FINAL VERIFICATION SUMMARY

### All Tests Passed Checklist
- [ ] Section 1: All 8 frontend tests passed
- [ ] Section 2: All 4 backend API tests passed
- [ ] Section 3: All features verified
- [ ] Section 4: All visual elements verified
- [ ] Section 5: All data persistence verified
- [ ] Section 6: All security tests passed
- [ ] Section 7: All outputs match expected format

### Sign-Off
- **Tested By**: ___________________
- **Date**: ___________________
- **Status**: ✅ PASSED / ❌ FAILED
- **Notes**: ___________________

---

**Document Version**: 1.0
**Last Updated**: 2025-10-24
**Status**: Ready for Testing

