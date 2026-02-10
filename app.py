"""
Streamlit Web Interface for Drone Operations Coordinator
"""
import streamlit as st
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Fix event loop for Streamlit
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

from config import Config
from agent.coordinator import get_coordinator
from integrations.sheets_sync import get_sheets_manager

# Page configuration
st.set_page_config(
    page_title="Skylark Drone Operations Coordinator",
    page_icon="🚁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B35;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stat-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .stat-value {
        font-size: 2rem;
        font-weight: bold;
        color: #FF6B35;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #666;
    }
    .stChatMessage {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state"""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'coordinator' not in st.session_state:
        st.session_state.coordinator = None
    
    if 'sheets_manager' not in st.session_state:
        st.session_state.sheets_manager = None
    
    if 'initialized' not in st.session_state:
        st.session_state.initialized = False


def validate_configuration():
    """Validate configuration and show errors if any"""
    errors = Config.validate()
    
    if errors:
        st.error("⚠️ Configuration Error")
        st.markdown("**Missing or invalid configuration:**")
        for error in errors:
            st.markdown(f"- {error}")
        
        st.markdown("---")
        st.markdown("**Setup Instructions:**")
        st.markdown("""
        1. **Get Google Gemini API Key:**
           - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
           - Create a new API key
           - Set `GEMINI_API_KEY` in your environment or `.env` file
        
        2. **Upload CSVs to Google Sheets:**
           - Upload `pilot_roster.csv`, `drone_fleet.csv`, `missions.csv` to Google Sheets
           - Share sheets with your service account email (from credentials.json)
           - Note the Sheet IDs from the URLs
        
        3. **Create Google Service Account:**
           - Go to [Google Cloud Console](https://console.cloud.google.com/)
           - Create a service account with Google Sheets API enabled
           - Download credentials JSON file as `credentials.json`
           - Place in the project root directory
        
        4. **Set Sheet IDs:**
           - Set `PILOT_ROSTER_SHEET_ID`, `DRONE_FLEET_SHEET_ID`, `MISSIONS_SHEET_ID`
           - In `.env` file or environment variables
        
        5. **Restart the application**
        """)
        
        return False
    
    return True


def initialize_services():
    """Initialize coordinator and sheets manager"""
    if st.session_state.initialized:
        return True
    
    try:
        with st.spinner("🚁 Initializing Drone Operations Coordinator..."):
            # Initialize sheets manager
            st.session_state.sheets_manager = get_sheets_manager()
            
            # Initialize coordinator
            st.session_state.coordinator = get_coordinator()
            
            st.session_state.initialized = True
            return True
            
    except Exception as e:
        st.error(f"❌ Initialization Error: {str(e)}")
        st.markdown("Please check your configuration and try again.")
        return False


def display_sidebar_stats():
    """Display summary statistics in sidebar"""
    st.sidebar.markdown("## 📊 Dashboard")
    
    try:
        stats = st.session_state.coordinator.get_summary_stats()
        
        if 'error' in stats:
            st.sidebar.error(f"Error loading stats: {stats['error']}")
            return
        
        # Pilots section
        st.sidebar.markdown("### 👨‍✈️ Pilots")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            st.markdown(f"<div class='stat-card'><div class='stat-value'>{stats['available_pilots']}</div><div class='stat-label'>Available</div></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='stat-card'><div class='stat-value'>{stats['assigned_pilots']}</div><div class='stat-label'>Assigned</div></div>", unsafe_allow_html=True)
        
        # Drones section
        st.sidebar.markdown("### 🚁 Drones")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            st.markdown(f"<div class='stat-card'><div class='stat-value'>{stats['available_drones']}</div><div class='stat-label'>Available</div></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='stat-card'><div class='stat-value'>{stats['deployed_drones']}</div><div class='stat-label'>Deployed</div></div>", unsafe_allow_html=True)
        
        # Missions section
        st.sidebar.markdown("### 📋 Missions")
        st.markdown(f"<div class='stat-card'><div class='stat-value'>{stats['total_missions']}</div><div class='stat-label'>Total Projects</div></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='stat-card'><div class='stat-value'>{stats['urgent_missions']}</div><div class='stat-label'>🔥 Urgent</div></div>", unsafe_allow_html=True)
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Stats"):
            st.session_state.sheets_manager.clear_cache()
            st.rerun()
        
    except Exception as e:
        st.sidebar.error(f"Error loading dashboard: {str(e)}")


def display_example_queries():
    """Display example queries in sidebar"""
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💡 Example Queries")
    
    examples = [
        "Show me all available pilots in Bangalore",
        "Find pilots with LiDAR and thermal skills",
        "What drones are currently in maintenance?",
        "Show me all urgent missions",
        "Assign pilot P001 and drone D002 to mission PRJ001",
        "Mark pilot P003 as On Leave from 2024-03-01",
        "Find best matches for mission PRJ002",
        "What conflicts exist in current assignments?",
        "Suggest reassignments for urgent mission PRJ001"
    ]
    
    for example in examples:
        if st.sidebar.button(f"📝 {example[:40]}...", key=example, use_container_width=True):
            # Add to chat
            st.session_state.messages.append({"role": "user", "content": example})
            st.rerun()


def main():
    """Main application"""
    initialize_session_state()
    
    # Header
    st.markdown("<div class='main-header'>🚁 Skylark Drone Operations Coordinator</div>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #666;'>AI-powered drone fleet and pilot management system</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Validate configuration
    if not validate_configuration():
        return
    
    # Initialize services
    if not initialize_services():
        return
    
    # Display sidebar stats
    display_sidebar_stats()
    display_example_queries()
    
    # Main chat interface
    st.markdown("### 💬 Chat with Coordinator")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Check if last message needs processing (from example buttons)
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        # Check if this message hasn't been responded to yet
        if len(st.session_state.messages) < 2 or st.session_state.messages[-2]["role"] != "assistant":
            prompt = st.session_state.messages[-1]["content"]
            
            # Get agent response
            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking..."):
                    try:
                        # Process message with chat history
                        response = st.session_state.coordinator.process_message(
                            prompt,
                            chat_history=st.session_state.messages[:-1]  # Exclude current message
                        )
                        
                        st.markdown(response)
                        
                        # Add assistant response to history
                        st.session_state.messages.append({"role": "assistant", "content": response})
                        
                    except Exception as e:
                        error_msg = f"❌ Error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    # Chat input
    if prompt := st.chat_input("Ask me about pilots, drones, or missions..."):
        # Add user message and rerun to process it
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()
    
    # Clear chat button
    if st.sidebar.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ About")
    st.sidebar.markdown("""
    **Skylark Drone Operations Coordinator** helps manage:
    - 👨‍✈️ Pilot roster and availability
    - 🚁 Drone fleet inventory
    - 📋 Mission assignments
    - ⚠️ Conflict detection
    - 🔄 Urgent reassignments
    
    Built with LangChain + Google Gemini
    """)


if __name__ == "__main__":
    main()
