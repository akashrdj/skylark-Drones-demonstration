# Skylark Drone Operations Coordinator

An AI-powered conversational agent for managing drone fleet operations, pilot roster, and mission assignments with intelligent conflict detection and urgent reassignment capabilities.

## 🚁 Overview

This system serves as an intelligent coordinator for Skylark Drones, handling:
- **Pilot Roster Management**: Track availability, skills, certifications, and assignments
- **Drone Inventory**: Monitor fleet status, capabilities, and maintenance schedules
- **Mission Assignment**: Match optimal pilot-drone pairs to missions with validation
- **Conflict Detection**: Identify double-bookings, skill mismatches, and resource conflicts
- **Urgent Reassignments**: Propose intelligent resource reallocation for high-priority missions

## 🏗️ Architecture

### Tech Stack
- **Frontend**: Streamlit (conversational web interface)
- **AI Framework**: LangChain with Google Gemini 1.5 Flash
- **Data Integration**: Google Sheets (2-way sync with gspread)
- **Backend Logic**: Python with pandas for data processing

### Project Structure
```
skylark/
├── agent/
│   ├── coordinator.py      # LangChain agent initialization
│   └── tools.py           # Custom tools for agent actions
├── integrations/
│   └── sheets_sync.py     # Google Sheets read/write operations
├── models/
│   ├── validators.py      # Conflict detection & edge case handling
│   └── matcher.py         # Pilot-mission matching algorithms
├── .streamlit/
│   └── config.toml        # Streamlit configuration
├── app.py                 # Main Streamlit application
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🔧 Setup Instructions

### 1. Prerequisites
- Python 3.9 or higher
- Google Cloud account (for Sheets API)
- Google AI Studio account (for Gemini API)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Google Sheets Setup

#### A. Upload CSV Files to Google Sheets
1. Go to [Google Sheets](https://sheets.google.com)
2. Upload these 3 CSV files (each as a separate spreadsheet):
   - `pilot_roster.csv`
   - `drone_fleet.csv`
   - `missions.csv`
3. Note the Sheet ID from each URL (the long string between `/d/` and `/edit`)
   - Example: `https://docs.google.com/spreadsheets/d/ABC123XYZ/edit`
   - Sheet ID: `ABC123XYZ`

#### B. Create Google Service Account
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable **Google Sheets API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"
4. Create Service Account:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "Service Account"
   - Fill in details and create
5. Create Key:
   - Click on the service account
   - Go to "Keys" tab
   - Click "Add Key" > "Create New Key"
   - Choose JSON format
   - Save as `credentials.json` in project root
6. Share Google Sheets:
   - Open each of the 3 Google Sheets
   - Click "Share" button
   - Add the service account email (from credentials.json: `client_email`)
   - Grant **Editor** permissions

### 4. Get Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the API key

### 5. Configure Environment Variables

Create a `.env` file in the project root:
```bash
# Copy from example
cp .env.example .env
```

Edit `.env` with your values:
```env
# Google Sheets Configuration
GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
PILOT_ROSTER_SHEET_ID=your_pilot_sheet_id_here
DRONE_FLEET_SHEET_ID=your_drone_sheet_id_here
MISSIONS_SHEET_ID=your_missions_sheet_id_here

# Google Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Sheet names (default: Sheet1)
PILOT_ROSTER_SHEET_NAME=Sheet1
DRONE_FLEET_SHEET_NAME=Sheet1
MISSIONS_SHEET_NAME=Sheet1
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## 🚀 Deployment to HuggingFace Spaces

### Step-by-Step Deployment

1. **Create HuggingFace Account**
   - Sign up at [huggingface.co](https://huggingface.co)

2. **Create New Space**
   - Go to Spaces > Create New Space
   - Choose **Streamlit** SDK
   - Name it (e.g., "skylark-drone-coordinator")
   - Set visibility (Public or Private)

3. **Upload Files**
   - Upload all project files via web interface or git:
   ```bash
   git init
   git remote add space https://huggingface.co/spaces/YOUR_USERNAME/skylark-drone-coordinator
   git add .
   git commit -m "Initial commit"
   git push space main
   ```

4. **Configure Secrets**
   - In Space settings, add these secrets:
     - `GEMINI_API_KEY`: Your Google Gemini API key
     - `PILOT_ROSTER_SHEET_ID`: Pilot roster sheet ID
     - `DRONE_FLEET_SHEET_ID`: Drone fleet sheet ID
     - `MISSIONS_SHEET_ID`: Missions sheet ID
   
5. **Upload Credentials File**
   - For `credentials.json`, either:
     - Option A: Add as a secret named `GOOGLE_CREDENTIALS_JSON` (paste entire JSON content)
     - Option B: Upload file directly (not recommended for public spaces)
   
   If using Option A, modify `config.py` to read from environment variable:
   ```python
   import json
   import os
   
   # In Config class, add:
   if os.getenv('GOOGLE_CREDENTIALS_JSON'):
       creds_dict = json.loads(os.getenv('GOOGLE_CREDENTIALS_JSON'))
       with open('credentials.json', 'w') as f:
           json.dump(creds_dict, f)
   ```

6. **Build and Deploy**
   - HuggingFace will automatically build and deploy
   - Wait for build to complete (check logs)
   - Access your app at: `https://huggingface.co/spaces/YOUR_USERNAME/skylark-drone-coordinator`

## 📖 Usage Guide

### Example Queries

**Roster Management:**
- "Show me all available pilots in Bangalore"
- "Find pilots with LiDAR and Mapping skills"
- "What certifications does pilot P001 have?"
- "Mark pilot P002 as On Leave starting 2024-03-15"
- "Update pilot P003 status to Available"

**Drone Inventory:**
- "List all drones with thermal capabilities"
- "Which drones are currently in maintenance?"
- "Show me available drones in Mumbai"
- "Mark drone D001 as Maintenance"
- "What's the status of drone D003?"

**Mission Queries:**
- "Show all urgent missions"
- "What are the requirements for mission PRJ001?"
- "List missions in Bangalore"

**Assignments:**
- "Find best matches for mission PRJ002"
- "Assign pilot P001 and drone D002 to mission PRJ001"
- "What conflicts exist in current assignments?"

**Urgent Reassignments:**
- "Suggest reassignments for urgent mission PRJ003"
- "We have an urgent thermal mission, what are my options?"

### Conflict Detection

The agent automatically checks for:
- ❌ **Double-booking**: Pilot or drone assigned to overlapping dates
- ⚠️ **Skill mismatch**: Pilot lacks required skills (warning, not blocker)
- ⚠️ **Cert mismatch**: Pilot lacks required certifications (warning)
- ❌ **Maintenance conflict**: Drone maintenance due before mission
- ⚠️ **Location mismatch**: Pilot and drone in different cities
- ❌ **Availability**: Pilot on leave or not available yet

### Status Updates

Status updates immediately sync to Google Sheets:
- **Pilot Status**: Available, On Leave, Assigned
- **Drone Status**: Available, Deployed, Maintenance

## 🧠 How It Works

### Agent Architecture

The system uses LangChain's tool-calling agent with Google Gemini:

1. **User Input** → Streamlit interface captures conversational query
2. **Agent Processing** → LangChain agent analyzes request and selects appropriate tools
3. **Tool Execution** → Tools query/update Google Sheets and run validations
4. **Response** → Agent synthesizes results into natural language response

### Tools Available to Agent

1. **query_pilots** - Search pilot roster by skill/cert/location/status
2. **query_drones** - Search drone fleet by capability/status/location
3. **query_missions** - Search missions by client/priority/location
4. **update_pilot_status** - Change pilot status (syncs to Sheets)
5. **update_drone_status** - Change drone status (syncs to Sheets)
6. **assign_resources** - Assign pilot+drone to mission with full validation
7. **find_matches** - Find best pilot/drone matches for a mission
8. **propose_reassignment** - Suggest reassignments for urgent missions

### Matching Algorithm

Scores pilots and drones on:
- **Skill Match** (40%): Required skills present
- **Certification Match** (40%): Required certifications present
- **Location Bonus** (20%): Same city as mission
- **Availability**: Must be available for mission dates

### Urgent Reassignment Logic

When an urgent mission needs resources:
1. Scans all active assignments for lower-priority missions
2. Identifies pilots/drones that match urgent mission requirements
3. Calculates priority difference (urgent vs. current)
4. Presents trade-offs: which mission gets delayed
5. Requires user confirmation before execution

## 🔍 Validation & Edge Cases

All handled automatically in `models/validators.py`:

| Edge Case | Handling | Type |
|-----------|----------|------|
| Overlapping pilot assignments | Blocked | ❌ Error |
| Overlapping drone assignments | Blocked | ❌ Error |
| Missing certifications | Warning | ⚠️ Warning |
| Missing skills | Warning | ⚠️ Warning |
| Maintenance conflict | Blocked | ❌ Error |
| Location mismatch | Warning | ⚠️ Warning |
| Pilot on leave | Blocked | ❌ Error |
| Pilot not yet available | Blocked | ❌ Error |
| Drone in maintenance | Blocked | ❌ Error |

## 🔒 Security Notes

- Never commit `credentials.json` or `.env` files
- Use environment variables for secrets in production
- Store credentials securely in HuggingFace Spaces secrets
- Limit Google Sheets access to specific service account
- Use read-only sheets for reference data if possible

## 🐛 Troubleshooting

### "Failed to connect to Google Sheets"
- Check `credentials.json` exists and is valid
- Verify Google Sheets API is enabled in Google Cloud Console
- Ensure sheets are shared with service account email

### "GEMINI_API_KEY is required"
- Verify `.env` file exists and contains `GEMINI_API_KEY`
- Check API key is valid at [Google AI Studio](https://makersuite.google.com/app/apikey)

### Agent not responding
- Check Streamlit console for errors
- Verify LangChain and dependencies installed correctly
- Ensure Gemini API quota not exceeded

### Cache not updating
- Click "Refresh Stats" in sidebar
- Cache TTL is 30 seconds (configurable in `config.py`)

## 📊 Data Schema

### Pilot Roster
| Column | Type | Example |
|--------|------|---------|
| pilot_id | string | P001 |
| name | string | John Doe |
| skills | string (comma-sep) | LiDAR, Mapping |
| certifications | string (comma-sep) | DGCA, Night Ops |
| location | string | Bangalore |
| status | string | Available |
| current_assignment | string | PRJ001 |
| available_from | date | 2024-02-15 |

### Drone Fleet
| Column | Type | Example |
|--------|------|---------|
| drone_id | string | D001 |
| model | string | DJI M300 |
| capabilities | string (comma-sep) | LiDAR, RGB |
| status | string | Available |
| location | string | Bangalore |
| current_assignment | string | PRJ001 |
| maintenance_due | date | 2024-03-01 |

### Missions
| Column | Type | Example |
|--------|------|---------|
| project_id | string | PRJ001 |
| client | string | TechCorp |
| location | string | Bangalore |
| required_skills | string (comma-sep) | LiDAR, Mapping |
| required_certs | string (comma-sep) | DGCA |
| start_date | date | 2024-02-20 |
| end_date | date | 2024-02-25 |
| priority | string | Urgent |

## 🤝 Contributing

This is an assignment submission. For questions or issues, contact the developer.

## 📝 License

This project is for educational/assignment purposes.

## 👨‍💻 Developer

Created as part of the Skylark Drones technical assignment.

---

**Built with ❤️ using LangChain, Google Gemini, and Streamlit**
