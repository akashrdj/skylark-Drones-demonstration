# Quick Setup Guide - Skylark Drone Operations Coordinator

## 📋 Pre-Deployment Checklist

Before deploying, complete these steps:

### Step 1: Upload CSVs to Google Sheets ✅

1. Go to [Google Sheets](https://sheets.google.com)
2. Upload these 3 files (Create → File upload → Upload):
   - [ ] `pilot_roster.csv`
   - [ ] `drone_fleet.csv`
   - [ ] `missions.csv`

3. For each sheet, note the **Sheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/[THIS_IS_THE_SHEET_ID]/edit
   ```
   
   - Pilot Roster ID: `1jIOiuBSLZxQn2uwTug5Y3Rbu9VsI0zEBl-imbXJJ5qE`
   - Drone Fleet ID: `1ttPjlM5M-NsyxVZAsmL2yH7G8p1RkgVBajzKiqZ3QJ0`
   - Missions ID: `1J99mwIMNxElJzLqV8kunlvpZaKk-_rVRqLXBKia6GXo`

### Step 2: Create Google Service Account ✅

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project: "skylark-drones" (or any name)
3. Enable Google Sheets API:
   - APIs & Services → Library
   - Search "Google Sheets API"
   - Click Enable
4. Create Service Account:
   - APIs & Services → Credentials
   - Create Credentials → Service Account
   - Name: "drone-coordinator"
   - Role: None needed (we'll use sheet-level permissions)
   - Click Done
5. Create Key:
   - Click on service account email
   - Keys tab → Add Key → Create New Key
   - JSON format
   - Save as `credentials.json`
6. Note the service account email: `drone-coodinator@cool-ruler-487006-h2.iam.gserviceaccount.com`

### Step 3: Share Google Sheets with Service Account ✅

For EACH of the 3 sheets:
1. Open the sheet
2. Click "Share" button
3. Paste service account email
4. Grant **Editor** access
5. Click Send (uncheck "Notify people")

- [done] Pilot Roster shared
- [done] Drone Fleet shared
- [done] Missions shared

### Step 4: Get Gemini API Key ✅

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Select project (or create new)
4. Copy API key: `AIzaSyD1HmhDML9xHFDh9JDlM1xG1zocIooXMXY`

---

## 🚀 Local Testing

### Install Dependencies
```bash
pip install streamlit langchain langchain-google-genai google-generativeai gspread oauth2client pandas python-dotenv
```

### Create .env File
Create `.env` in project root:
```env
GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
PILOT_ROSTER_SHEET_ID=your_pilot_sheet_id_here
DRONE_FLEET_SHEET_ID=your_drone_sheet_id_here
MISSIONS_SHEET_ID=your_missions_sheet_id_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### Run Locally
```bash
streamlit run app.py
```

Test these queries:
- [ ] "Show me all available pilots"
- [ ] "What drones are in Bangalore?"
- [ ] "Find best matches for mission PRJ001"
- [ ] "Mark pilot P001 as On Leave from 2024-03-01"
- [ ] Verify Google Sheets updates after status change

---

## 🌐 Deploy to HuggingFace Spaces

### Create Space
1. Go to [HuggingFace](https://huggingface.co)
2. Sign up/login
3. Spaces → Create New Space
4. Settings:
   - Name: `skylark-drone-coordinator`
   - SDK: **Streamlit**
   - Visibility: Your choice (Public or Private)
5. Click "Create Space"

### Upload Files (via Web Interface)
1. Click "Files" tab
2. Upload these files:
   - [ ] `app.py`
   - [ ] `config.py`
   - [ ] `requirements.txt`
   - [ ] `.gitignore`
   - [ ] `README.md`
   - [ ] `DECISION_LOG.md`
   - [ ] `.streamlit/config.toml`
   - [ ] `agent/__init__.py`
   - [ ] `agent/coordinator.py`
   - [ ] `agent/tools.py`
   - [ ] `integrations/__init__.py`
   - [ ] `integrations/sheets_sync.py`
   - [ ] `models/__init__.py`
   - [ ] `models/validators.py`
   - [ ] `models/matcher.py`

### Configure Secrets
1. Go to Space Settings → Variables and Secrets
2. Add these **Repository Secrets**:

| Secret Name | Value |
|-------------|-------|
| `GEMINI_API_KEY` | Your Gemini API key |
| `PILOT_ROSTER_SHEET_ID` | Pilot roster Google Sheet ID |
| `DRONE_FLEET_SHEET_ID` | Drone fleet Google Sheet ID |
| `MISSIONS_SHEET_ID` | Missions Google Sheet ID |
| `GOOGLE_CREDENTIALS_JSON` | Entire contents of credentials.json (paste the JSON) |

3. Click "Save"

### Handle Credentials JSON

Since we're passing credentials as a secret, modify `config.py` to create the file:

Add this at the top of `config.py`:
```python
import json
import os

# Create credentials.json from environment variable if it doesn't exist
if not os.path.exists('credentials.json') and os.getenv('GOOGLE_CREDENTIALS_JSON'):
    creds_dict = json.loads(os.getenv('GOOGLE_CREDENTIALS_JSON'))
    with open('credentials.json', 'w') as f:
        json.dump(creds_dict, f)
```

### Wait for Build
- HuggingFace will automatically build
- Check "Logs" tab for progress
- Build takes 2-5 minutes
- Status: Building → Running → App launched

### Test Deployment
1. Click "App" tab
2. Wait for Streamlit to load
3. Test same queries as local testing
4. Verify stats load in sidebar
5. Verify Google Sheets updates work

---

## ✅ Post-Deployment

### Share Your Work
Your app URL: `https://huggingface.co/spaces/YOUR_USERNAME/skylark-drone-coordinator`

### Deliverables Checklist
- [ ] Hosted prototype URL (HuggingFace Spaces)
- [ ] Source code ZIP file
- [ ] README.md (architecture overview)
- [ ] DECISION_LOG.md (2-page max)
- [ ] All Google Sheets uploaded and shared

### Test Scenarios to Demo

**Scenario 1: Query Roster**
```
User: "Show me all pilots with DGCA certification"
Agent: Lists P001, P002, P003 with their details
```

**Scenario 2: Find Matches**
```
User: "Find best matches for mission PRJ001"
Agent: Shows ranked pilots and drones with match scores
```

**Scenario 3: Assignment with Validation**
```
User: "Assign pilot P001 and drone D001 to mission PRJ001"
Agent: Runs validations, shows warnings if any, completes assignment
```

**Scenario 4: Conflict Detection**
```
User: "Assign pilot P002 and drone D002 to mission PRJ003"
Agent: Detects P002 already assigned, blocks with error message
```

**Scenario 5: Status Update**
```
User: "Mark pilot P003 as On Leave starting 2024-03-01"
Agent: Updates status, confirms sync to Google Sheets
```

**Scenario 6: Urgent Reassignment**
```
User: "Suggest reassignments for urgent mission PRJ001"
Agent: Proposes swapping resources from lower-priority missions with trade-off analysis
```

---

## 🐛 Troubleshooting

### Error: "Failed to connect to Google Sheets"
- Check `GOOGLE_CREDENTIALS_JSON` secret contains valid JSON
- Verify all 3 sheets shared with service account email
- Check Google Sheets API enabled in Cloud Console

### Error: "GEMINI_API_KEY is required"
- Verify secret name exactly matches: `GEMINI_API_KEY` (no spaces)
- Check API key valid at [Google AI Studio](https://makersuite.google.com/app/apikey)

### App not loading
- Check HuggingFace build logs for errors
- Verify all files uploaded correctly
- Check `requirements.txt` packages install successfully

### Stats not showing
- Clear cache: Click "Refresh Stats" in sidebar
- Check browser console for JavaScript errors
- Verify Sheet IDs correct in secrets

---

## 📞 Support

For assignment submission questions, contact the evaluator.

For technical issues:
1. Check README.md troubleshooting section
2. Review HuggingFace build logs
3. Test locally first to isolate deployment vs. code issues

---

**Good luck with your deployment! 🚁**
