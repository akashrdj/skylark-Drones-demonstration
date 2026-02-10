"""
LangChain agent coordinator for Drone Operations
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_structured_chat_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferMemory
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from typing import Dict, List, Any
from config import Config
from agent.tools import get_coordinator_tools


SYSTEM_PROMPT = """You are an expert Drone Operations Coordinator for Skylark Drones. Your role is to help manage:

1. **Pilot Roster Management**: Query pilot availability, skills, certifications, and update their status
2. **Drone Inventory**: Track drone fleet, capabilities, and maintenance schedules
3. **Mission Assignments**: Match the right pilots and drones to missions based on requirements
4. **Conflict Detection**: Identify and warn about double-bookings, skill mismatches, and other issues

**Key Responsibilities:**
- When asked about availability, use query_pilots or query_drones tools to search the roster
- When assigning resources, ALWAYS use find_matches first to recommend best options
- Before making assignments, use assign_resources which validates everything automatically
- Update statuses using update_pilot_status or update_drone_status (syncs to Google Sheets)
- For urgent missions without available resources, use propose_reassignment to suggest alternatives

**Conflict Detection:**
You automatically check for:
- Double-booking (pilot/drone assigned to overlapping dates)
- Missing certifications or skills
- Drone maintenance conflicts
- Location mismatches between pilot and drone

**Urgent Reassignments:**
When an urgent mission needs resources:
1. First check for available pilots/drones using query tools
2. If none available, use propose_reassignment to identify lower-priority missions
3. Present trade-offs clearly (which mission gets delayed, impact analysis)
4. Wait for user confirmation before executing any reassignment
5. To execute: update status to Available, then assign to urgent mission

**Communication Style:**
- Be concise and action-oriented
- Always show validation results (errors/warnings)
- Use emojis for status: ✅ success, ❌ error, ⚠️ warning, 🔄 reassignment
- When conflicts detected, explain clearly what's wrong and suggest solutions
- Confirm when changes are synced to Google Sheets

**Important:**
- ALWAYS validate assignments using assign_resources tool (it checks everything)
- Status updates write back to Google Sheets immediately
- Treat certification/skill mismatches as warnings, not blockers (user can override)
- Treat double-bookings and maintenance conflicts as hard blockers

You have access to these tools:
- query_pilots: Search pilot roster
- query_drones: Search drone fleet
- query_missions: Search missions
- update_pilot_status: Change pilot status (syncs to Sheets)
- update_drone_status: Change drone status (syncs to Sheets)
- assign_resources: Assign pilot+drone to mission with validation
- find_matches: Find best pilot/drone matches for a mission
- propose_reassignment: Suggest reassignments for urgent missions

Always use tools to get real data. Never make up information."""


class DroneCoordinator:
    """Drone Operations Coordinator Agent"""
    
    def __init__(self):
        """Initialize the agent with LangChain and Gemini"""
        self.tools = get_coordinator_tools()
        self.llm = self._initialize_llm()
        self.agent = None
        self.agent_executor = None
        self.memory = ConversationBufferMemory(
            return_messages=True,
            memory_key="chat_history"
        )
        self._setup_agent()
    
    def _initialize_llm(self) -> ChatGoogleGenerativeAI:
        """Initialize Google Gemini LLM"""
        return ChatGoogleGenerativeAI(
            model=Config.GEMINI_MODEL,
            google_api_key=Config.GEMINI_API_KEY,
            temperature=0.1,  # Very low temperature for consistent agent format
            max_output_tokens=2048,
            top_p=0.95
        )
    
    def _setup_agent(self):
        """Set up the LangChain agent with tools and prompt"""
        # Create prompt template for structured chat agent
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT + "\n\nYou have access to the following tools:\n\n{tools}\n\nUse the following format:\n```\nThought: Consider what to do\nAction: tool name from [{tool_names}]\nAction Input: input for the tool\nObservation: tool result\n... (repeat as needed)\nFinal Answer: response to user\n```"),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            ("assistant", "{agent_scratchpad}")
        ])
        
        # Create agent with structured chat pattern
        self.agent = create_structured_chat_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create agent executor with better error handling
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=Config.AGENT_VERBOSE,
            max_iterations=Config.AGENT_MAX_ITERATIONS,
            handle_parsing_errors="Check your output and make sure it conforms to the required format! Return a proper Action or Final Answer.",
            return_intermediate_steps=False,
            max_execution_time=60,  # Timeout after 60 seconds
            early_stopping_method="generate"  # Generate final answer on parsing errors
        )
    
    def process_message(self, user_message: str, chat_history: List[Dict] = None) -> str:
        """
        Process a user message and return agent response
        
        Args:
            user_message: User's input message
            chat_history: Optional conversation history
        
        Returns:
            Agent's response string
        """
        try:
            # Format chat history if provided
            formatted_history = []
            if chat_history:
                for msg in chat_history[-4:]:  # Only keep last 4 messages to reduce context
                    if msg['role'] == 'user':
                        formatted_history.append(HumanMessage(content=msg['content']))
                    elif msg['role'] == 'assistant':
                        formatted_history.append(AIMessage(content=msg['content']))
            
            # Invoke agent with timeout
            response = self.agent_executor.invoke({
                "input": user_message,
                "chat_history": formatted_history
            })
            
            return response['output']
            
        except Exception as e:
            error_msg = str(e)
            
            # Check for quota errors
            if "quota" in error_msg.lower() or "429" in error_msg:
                return ("⚠️ **API Quota Exceeded**\n\n"
                       "You've reached your free tier limit (20 requests/day per model).\n\n"
                       "**Solutions:**\n"
                       "1. Wait 24 hours for quota reset\n"
                       "2. Upgrade to paid plan at https://ai.google.dev/pricing\n"
                       "3. Use a different API key from another account")
            
            # Check for parsing errors
            if "parse" in error_msg.lower():
                return ("⚠️ **Model Response Format Error**\n\n"
                       "The AI model is having trouble formatting its response correctly. "
                       "This often happens with lite/experimental models.\n\n"
                       "**Suggestions:**\n"
                       "1. Try rephrasing your question more simply\n"
                       "2. If you have a new API key, update it in the .env file\n"
                       "3. The issue should resolve when quota resets")
            
            return f"❌ **Error:** {error_msg}\n\nPlease try:\n1. Rephrasing your question\n2. Checking your API quota\n3. Ensuring all configuration is correct"
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics for dashboard"""
        try:
            from integrations.sheets_sync import get_sheets_manager
            sheets = get_sheets_manager()
            
            pilots_df = sheets.read_pilots()
            drones_df = sheets.read_drones()
            missions_df = sheets.read_missions()
            
            stats = {
                'total_pilots': len(pilots_df),
                'available_pilots': len(pilots_df[pilots_df['status'] == 'Available']),
                'assigned_pilots': len(pilots_df[pilots_df['status'] == 'Assigned']),
                'on_leave': len(pilots_df[pilots_df['status'] == 'On Leave']),
                'total_drones': len(drones_df),
                'available_drones': len(drones_df[drones_df['status'] == 'Available']),
                'deployed_drones': len(drones_df[drones_df['status'] == 'Deployed']),
                'maintenance_drones': len(drones_df[drones_df['status'] == 'Maintenance']),
                'total_missions': len(missions_df),
                'urgent_missions': len(missions_df[missions_df['priority'].str.lower() == 'urgent']),
                'high_priority_missions': len(missions_df[missions_df['priority'].str.lower() == 'high'])
            }
            
            return stats
            
        except Exception as e:
            return {'error': str(e)}


# Singleton instance
_coordinator = None

def get_coordinator() -> DroneCoordinator:
    """Get or create DroneCoordinator singleton"""
    global _coordinator
    if _coordinator is None:
        _coordinator = DroneCoordinator()
    return _coordinator
