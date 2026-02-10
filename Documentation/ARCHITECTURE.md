# System Architecture Diagram

## High-Level Architecture

```mermaid
graph TB
    User[👤 User] --> Streamlit[🎨 Streamlit Interface<br/>app.py]
    
    Streamlit --> Agent[🤖 LangChain Agent<br/>coordinator.py]
    
    Agent --> Tools{🔧 Agent Tools<br/>tools.py}
    
    Tools --> Query[📋 Query Tools<br/>- query_pilots<br/>- query_drones<br/>- query_missions]
    Tools --> Update[✏️ Update Tools<br/>- update_pilot_status<br/>- update_drone_status]
    Tools --> Assign[🎯 Assignment Tools<br/>- assign_resources<br/>- find_matches]
    Tools --> Reassign[🔄 Reassignment<br/>- propose_reassignment]
    
    Query --> Sheets[📊 Sheets Manager<br/>sheets_sync.py]
    Update --> Sheets
    Assign --> Validators
    Assign --> Sheets
    Reassign --> Matcher
    
    Validators[✅ Validators<br/>validators.py<br/>- Conflict detection<br/>- Edge case handling]
    
    Matcher[🎯 Matcher<br/>matcher.py<br/>- Scoring algorithm<br/>- Reassignment logic]
    
    Sheets --> GSheets[(📗 Google Sheets<br/>- Pilot Roster<br/>- Drone Fleet<br/>- Missions)]
    
    Agent --> Gemini[🧠 Google Gemini<br/>1.5 Flash]
    
    style User fill:#FF6B35
    style Streamlit fill:#4299E1
    style Agent fill:#48BB78
    style Tools fill:#ED8936
    style Sheets fill:#9F7AEA
    style GSheets fill:#38B2AC
    style Gemini fill:#F56565
```

## Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit UI
    participant A as Agent
    participant T as Tools
    participant V as Validators
    participant GS as Google Sheets
    
    U->>S: "Assign pilot P001 and drone D001 to PRJ001"
    S->>A: Process message
    A->>A: Analyze intent
    A->>T: Call assign_resources tool
    
    T->>GS: Read pilot data
    GS-->>T: Pilot P001 details
    
    T->>GS: Read drone data
    GS-->>T: Drone D001 details
    
    T->>GS: Read mission data
    GS-->>T: Mission PRJ001 details
    
    T->>V: Validate assignment
    V->>V: Check double-booking
    V->>V: Check certifications
    V->>V: Check maintenance
    V->>V: Check location
    V-->>T: Validation results
    
    alt Validation Failed
        T-->>A: Error message
        A-->>S: "❌ Assignment blocked: [reasons]"
        S-->>U: Show error
    else Validation Passed
        T->>GS: Update pilot assignment
        T->>GS: Update drone status
        GS-->>T: Success
        T-->>A: "✅ Assignment successful"
        A-->>S: Confirmation message
        S-->>U: Show success
    end
```

## Tool Interaction Flow

```mermaid
graph LR
    A[Agent] --> T1[query_pilots]
    A --> T2[query_drones]
    A --> T3[query_missions]
    A --> T4[update_pilot_status]
    A --> T5[update_drone_status]
    A --> T6[assign_resources]
    A --> T7[find_matches]
    A --> T8[propose_reassignment]
    
    T1 --> SM[Sheets Manager]
    T2 --> SM
    T3 --> SM
    T4 --> SM
    T5 --> SM
    T6 --> V[Validators]
    T6 --> SM
    T7 --> M[Matcher]
    T8 --> M
    
    V --> SM
    M --> SM
    
    SM --> GS[(Google Sheets)]
    
    style A fill:#48BB78
    style SM fill:#9F7AEA
    style V fill:#F6AD55
    style M fill:#FC8181
    style GS fill:#38B2AC
```

## Conflict Detection Flow

```mermaid
graph TD
    Start[Assignment Request] --> V1{Pilot Available?}
    V1 -->|No| E1[❌ Error: Pilot on leave]
    V1 -->|Yes| V2{Double-booking?}
    
    V2 -->|Yes| E2[❌ Error: Overlapping dates]
    V2 -->|No| V3{Drone Available?}
    
    V3 -->|No| E3[❌ Error: Drone in maintenance]
    V3 -->|Yes| V4{Maintenance Due?}
    
    V4 -->|Yes| E4[❌ Error: Maintenance conflict]
    V4 -->|No| V5{Has Certifications?}
    
    V5 -->|No| W1[⚠️ Warning: Missing certs]
    V5 -->|Yes| V6{Has Skills?}
    
    V6 -->|No| W2[⚠️ Warning: Skill mismatch]
    V6 -->|Yes| V7{Location Match?}
    
    V7 -->|No| W3[⚠️ Warning: Location mismatch]
    V7 -->|Yes| Success[✅ Proceed with Assignment]
    
    W1 --> Success
    W2 --> Success
    W3 --> Success
    
    style E1 fill:#FC8181
    style E2 fill:#FC8181
    style E3 fill:#FC8181
    style E4 fill:#FC8181
    style W1 fill:#F6AD55
    style W2 fill:#F6AD55
    style W3 fill:#F6AD55
    style Success fill:#68D391
```

## Matching Algorithm

```mermaid
graph TB
    Mission[Mission Requirements] --> Parse[Parse Requirements]
    Parse --> Skills[Required Skills]
    Parse --> Certs[Required Certifications]
    Parse --> Location[Mission Location]
    
    Pilots[(Available Pilots)] --> Filter[Filter Candidates]
    
    Skills --> Filter
    Certs --> Filter
    Location --> Filter
    
    Filter --> Score[Calculate Scores]
    
    Score --> S1[Skill Match<br/>40% weight]
    Score --> S2[Cert Match<br/>40% weight]
    Score --> S3[Location Match<br/>20% weight]
    
    S1 --> Rank[Rank by Overall Score]
    S2 --> Rank
    S3 --> Rank
    
    Rank --> Top5[Return Top 5 Matches]
    
    style Mission fill:#4299E1
    style Pilots fill:#9F7AEA
    style Rank fill:#48BB78
    style Top5 fill:#68D391
```

## Urgent Reassignment Logic

```mermaid
graph TB
    Urgent[Urgent Mission<br/>Needs Resources] --> Scan[Scan Active Assignments]
    
    Scan --> Filter{Priority < Urgent?}
    Filter -->|No| Skip[Skip - Can't reassign]
    Filter -->|Yes| Match{Pilot Matches<br/>Requirements?}
    
    Match -->|No| Skip
    Match -->|Yes| Score[Calculate Match Score]
    
    Score --> Check{Score >= 0.5?}
    Check -->|No| Skip
    Check -->|Yes| Suggest[Add to Suggestions]
    
    Suggest --> Rank[Rank by:<br/>1. Priority Difference<br/>2. Skill Match<br/>3. Cert Match]
    
    Rank --> Present[Present Top 3<br/>with Trade-offs]
    
    Present --> User{User Confirms?}
    User -->|No| Cancel[Cancel Reassignment]
    User -->|Yes| Execute[Execute Reassignment]
    
    Execute --> Clear[Clear Old Assignment]
    Clear --> Assign[Assign to Urgent Mission]
    Assign --> Sync[Sync to Google Sheets]
    
    style Urgent fill:#FC8181
    style Suggest fill:#F6AD55
    style Execute fill:#68D391
    style Sync fill:#38B2AC
```

---

## Component Responsibilities

### 🎨 Streamlit UI (app.py)
- Chat interface
- Display conversation history
- Show dashboard stats
- Handle user input
- Error display

### 🤖 Agent Coordinator (coordinator.py)
- Initialize LangChain agent
- Manage conversation memory
- Route requests to appropriate tools
- Synthesize responses

### 🔧 Tools (tools.py)
- 8 tools for agent actions
- Input validation
- Error handling
- Google Sheets interaction

### ✅ Validators (validators.py)
- Date overlap detection
- Certification validation
- Skill validation
- Maintenance checks
- Location verification

### 🎯 Matcher (matcher.py)
- Pilot-to-mission scoring
- Drone-to-mission scoring
- Reassignment suggestions
- Priority comparison

### 📊 Sheets Manager (sheets_sync.py)
- Google Sheets authentication
- Read operations (with cache)
- Write operations (immediate)
- Cache management

---

## Technology Stack

```
┌─────────────────────────────────────────┐
│         User Interface Layer            │
│  Streamlit 1.31.0 + Custom CSS          │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│         Agent Orchestration             │
│  LangChain 0.1.10 + Gemini 1.5 Flash    │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│         Business Logic Layer            │
│  Validators + Matcher (Python)          │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│         Data Integration Layer          │
│  gspread + oauth2client                 │
└─────────────────────────────────────────┘
                  │
┌─────────────────────────────────────────┐
│         Data Storage                    │
│  Google Sheets (3 spreadsheets)         │
└─────────────────────────────────────────┘
```

---

**Visual architecture complete!** 🎨
