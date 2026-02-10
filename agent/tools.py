"""
LangChain tools for the Drone Operations Coordinator agent
"""
from langchain.tools import BaseTool
from typing import Optional, Type
from pydantic import BaseModel, Field
import json
from integrations.sheets_sync import get_sheets_manager
from models.validators import run_all_validations
from models.matcher import (
    find_available_pilots,
    find_available_drones,
    suggest_reassignments
)


# Input schemas for tools
class QueryPilotsInput(BaseModel):
    """Input for QueryPilots tool"""
    skill: Optional[str] = Field(None, description="Skill to filter by (e.g., 'Mapping', 'LiDAR')")
    certification: Optional[str] = Field(None, description="Certification to filter by (e.g., 'DGCA')")
    location: Optional[str] = Field(None, description="Location to filter by (e.g., 'Bangalore')")
    status: Optional[str] = Field(None, description="Status to filter by (e.g., 'Available', 'Assigned', 'On Leave')")


class QueryDronesInput(BaseModel):
    """Input for QueryDrones tool"""
    capability: Optional[str] = Field(None, description="Capability to filter by (e.g., 'LiDAR', 'Thermal')")
    status: Optional[str] = Field(None, description="Status to filter by (e.g., 'Available', 'Deployed', 'Maintenance')")
    location: Optional[str] = Field(None, description="Location to filter by")


class QueryMissionsInput(BaseModel):
    """Input for QueryMissions tool"""
    client: Optional[str] = Field(None, description="Client name to filter by")
    priority: Optional[str] = Field(None, description="Priority level (e.g., 'Urgent', 'High', 'Standard')")
    location: Optional[str] = Field(None, description="Mission location")


class UpdatePilotStatusInput(BaseModel):
    """Input for UpdatePilotStatus tool"""
    pilot_id: str = Field(..., description="Pilot ID (e.g., 'P001')")
    status: str = Field(..., description="New status: 'Available', 'On Leave', or 'Assigned'")
    available_from: Optional[str] = Field(None, description="Availability date in YYYY-MM-DD format (optional)")


class UpdateDroneStatusInput(BaseModel):
    """Input for UpdateDroneStatus tool"""
    drone_id: str = Field(..., description="Drone ID (e.g., 'D001')")
    status: str = Field(..., description="New status: 'Available', 'Deployed', or 'Maintenance'")
    current_assignment: Optional[str] = Field(None, description="Current assignment/mission ID (optional)")


class AssignResourcesInput(BaseModel):
    """Input for AssignResources tool"""
    pilot_id: str = Field(..., description="Pilot ID to assign")
    drone_id: str = Field(..., description="Drone ID to assign")
    mission_id: str = Field(..., description="Mission ID to assign to")


class ProposeReassignmentInput(BaseModel):
    """Input for ProposeReassignment tool"""
    mission_id: str = Field(..., description="Urgent mission ID that needs resources")


class FindMatchesInput(BaseModel):
    """Input for FindMatches tool"""
    mission_id: str = Field(..., description="Mission ID to find matches for")


# Tool implementations
class QueryPilotsTool(BaseTool):
    name = "query_pilots"
    description = """Query pilot roster by skill, certification, location, or status. 
    Returns list of matching pilots with their details. 
    Use this to find available pilots or check pilot information."""
    args_schema: Type[BaseModel] = QueryPilotsInput
    
    def _run(self, skill: Optional[str] = None, certification: Optional[str] = None, 
             location: Optional[str] = None, status: Optional[str] = None) -> str:
        try:
            sheets = get_sheets_manager()
            pilots_df = sheets.read_pilots()
            
            # Apply filters
            if skill:
                pilots_df = pilots_df[pilots_df['skills'].str.contains(skill, case=False, na=False)]
            if certification:
                pilots_df = pilots_df[pilots_df['certifications'].str.contains(certification, case=False, na=False)]
            if location:
                pilots_df = pilots_df[pilots_df['location'].str.contains(location, case=False, na=False)]
            if status:
                pilots_df = pilots_df[pilots_df['status'].str.contains(status, case=False, na=False)]
            
            if pilots_df.empty:
                return "No pilots found matching the criteria."
            
            # Format results
            results = []
            for idx, pilot in pilots_df.iterrows():
                results.append({
                    'pilot_id': pilot['pilot_id'],
                    'name': pilot['name'],
                    'skills': pilot['skills'],
                    'certifications': pilot['certifications'],
                    'location': pilot['location'],
                    'status': pilot['status'],
                    'current_assignment': pilot.get('current_assignment', ''),
                    'available_from': pilot.get('available_from', '')
                })
            
            return json.dumps(results, indent=2)
            
        except Exception as e:
            return f"Error querying pilots: {str(e)}"


class QueryDronesTool(BaseTool):
    name = "query_drones"
    description = """Query drone fleet by capability, status, or location. 
    Returns list of matching drones with their details. 
    Use this to find available drones or check drone information."""
    args_schema: Type[BaseModel] = QueryDronesInput
    
    def _run(self, capability: Optional[str] = None, status: Optional[str] = None, 
             location: Optional[str] = None) -> str:
        try:
            sheets = get_sheets_manager()
            drones_df = sheets.read_drones()
            
            # Apply filters
            if capability:
                drones_df = drones_df[drones_df['capabilities'].str.contains(capability, case=False, na=False)]
            if status:
                drones_df = drones_df[drones_df['status'].str.contains(status, case=False, na=False)]
            if location:
                drones_df = drones_df[drones_df['location'].str.contains(location, case=False, na=False)]
            
            if drones_df.empty:
                return "No drones found matching the criteria."
            
            # Format results
            results = []
            for idx, drone in drones_df.iterrows():
                results.append({
                    'drone_id': drone['drone_id'],
                    'model': drone['model'],
                    'capabilities': drone['capabilities'],
                    'status': drone['status'],
                    'location': drone['location'],
                    'current_assignment': drone.get('current_assignment', ''),
                    'maintenance_due': drone.get('maintenance_due', '')
                })
            
            return json.dumps(results, indent=2)
            
        except Exception as e:
            return f"Error querying drones: {str(e)}"


class QueryMissionsTool(BaseTool):
    name = "query_missions"
    description = """Query missions by client, priority, or location. 
    Returns list of matching missions with their requirements. 
    Use this to find mission details or check requirements."""
    args_schema: Type[BaseModel] = QueryMissionsInput
    
    def _run(self, client: Optional[str] = None, priority: Optional[str] = None, 
             location: Optional[str] = None) -> str:
        try:
            sheets = get_sheets_manager()
            missions_df = sheets.read_missions()
            
            # Apply filters
            if client:
                missions_df = missions_df[missions_df['client'].str.contains(client, case=False, na=False)]
            if priority:
                missions_df = missions_df[missions_df['priority'].str.contains(priority, case=False, na=False)]
            if location:
                missions_df = missions_df[missions_df['location'].str.contains(location, case=False, na=False)]
            
            if missions_df.empty:
                return "No missions found matching the criteria."
            
            # Format results
            results = []
            for idx, mission in missions_df.iterrows():
                results.append({
                    'project_id': mission['project_id'],
                    'client': mission['client'],
                    'location': mission['location'],
                    'required_skills': mission['required_skills'],
                    'required_certs': mission['required_certs'],
                    'start_date': mission['start_date'],
                    'end_date': mission['end_date'],
                    'priority': mission['priority']
                })
            
            return json.dumps(results, indent=2)
            
        except Exception as e:
            return f"Error querying missions: {str(e)}"


class UpdatePilotStatusTool(BaseTool):
    name = "update_pilot_status"
    description = """Update pilot status (Available, On Leave, Assigned) and sync to Google Sheets. 
    Use this when pilot status changes. IMPORTANT: This writes back to Google Sheets."""
    args_schema: Type[BaseModel] = UpdatePilotStatusInput
    
    def _run(self, pilot_id: str, status: str, available_from: Optional[str] = None) -> str:
        try:
            sheets = get_sheets_manager()
            
            # Validate status
            valid_statuses = ['Available', 'On Leave', 'Assigned']
            if status not in valid_statuses:
                return f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            
            # Update in Google Sheets
            success = sheets.update_pilot_status(pilot_id, status, available_from)
            
            if success:
                msg = f"✅ Successfully updated pilot {pilot_id} status to '{status}'"
                if available_from:
                    msg += f" (available from {available_from})"
                msg += ". Changes synced to Google Sheets."
                return msg
            else:
                return f"Failed to update pilot {pilot_id} status."
                
        except Exception as e:
            return f"Error updating pilot status: {str(e)}"


class UpdateDroneStatusTool(BaseTool):
    name = "update_drone_status"
    description = """Update drone status (Available, Deployed, Maintenance) and sync to Google Sheets. 
    Use this when drone status changes. IMPORTANT: This writes back to Google Sheets."""
    args_schema: Type[BaseModel] = UpdateDroneStatusInput
    
    def _run(self, drone_id: str, status: str, current_assignment: Optional[str] = None) -> str:
        try:
            sheets = get_sheets_manager()
            
            # Validate status
            valid_statuses = ['Available', 'Deployed', 'Maintenance']
            if status not in valid_statuses:
                return f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            
            # Update in Google Sheets
            success = sheets.update_drone_status(drone_id, status, current_assignment)
            
            if success:
                msg = f"✅ Successfully updated drone {drone_id} status to '{status}'"
                if current_assignment:
                    msg += f" (assigned to {current_assignment})"
                msg += ". Changes synced to Google Sheets."
                return msg
            else:
                return f"Failed to update drone {drone_id} status."
                
        except Exception as e:
            return f"Error updating drone status: {str(e)}"


class AssignResourcesTool(BaseTool):
    name = "assign_resources"
    description = """Assign pilot and drone to a mission with full validation. 
    Checks for conflicts, double-bookings, skill/cert mismatches, and location issues. 
    Updates Google Sheets if validation passes."""
    args_schema: Type[BaseModel] = AssignResourcesInput
    
    def _run(self, pilot_id: str, drone_id: str, mission_id: str) -> str:
        try:
            sheets = get_sheets_manager()
            pilots_df = sheets.read_pilots()
            drones_df = sheets.read_drones()
            missions_df = sheets.read_missions()
            
            # Run all validations
            validation_results = run_all_validations(
                pilot_id, drone_id, mission_id,
                pilots_df, drones_df, missions_df
            )
            
            errors = validation_results.get('errors', [])
            warnings = validation_results.get('warnings', [])
            
            # Format response
            response = []
            
            if errors:
                response.append("❌ ASSIGNMENT BLOCKED - Critical errors found:")
                for error in errors:
                    response.append(f"  • {error}")
                return "\n".join(response)
            
            # No blocking errors, proceed with assignment
            if warnings:
                response.append("⚠️  Warning - Non-critical issues detected:")
                for warning in warnings:
                    response.append(f"  • {warning}")
                response.append("")
            
            # Update assignments in Google Sheets
            sheets.update_pilot_assignment(pilot_id, mission_id)
            sheets.update_drone_status(drone_id, 'Deployed', mission_id)
            
            response.append(f"✅ Successfully assigned:")
            response.append(f"  • Pilot: {pilot_id} → Mission: {mission_id}")
            response.append(f"  • Drone: {drone_id} → Mission: {mission_id}")
            response.append("  • Changes synced to Google Sheets")
            
            return "\n".join(response)
            
        except Exception as e:
            return f"Error assigning resources: {str(e)}"


class FindMatchesTool(BaseTool):
    name = "find_matches"
    description = """Find best matching pilots and drones for a specific mission. 
    Returns ranked lists based on skills, certifications, capabilities, and location. 
    Use this to help select the best resources for a mission."""
    args_schema: Type[BaseModel] = FindMatchesInput
    
    def _run(self, mission_id: str) -> str:
        try:
            sheets = get_sheets_manager()
            pilots_df = sheets.read_pilots()
            drones_df = sheets.read_drones()
            missions_df = sheets.read_missions()
            
            # Get mission details
            mission = missions_df[missions_df['project_id'] == mission_id]
            if mission.empty:
                return f"Mission {mission_id} not found."
            
            mission_row = mission.iloc[0]
            
            # Find matches
            pilot_matches = find_available_pilots(mission_row, pilots_df, top_n=5)
            drone_matches = find_available_drones(mission_row, drones_df, top_n=5)
            
            response = [f"Best matches for Mission {mission_id} ({mission_row['client']}):\n"]
            
            # Pilot matches
            response.append("PILOTS (Top 5):")
            if pilot_matches:
                for i, match in enumerate(pilot_matches, 1):
                    response.append(f"{i}. {match['pilot_id']} - {match['name']}")
                    response.append(f"   Skills: {match['skills']}")
                    response.append(f"   Location: {match['location']}")
                    response.append(f"   Match Score: {match['overall_score']:.2f} (Skill: {match['skill_match']:.2f}, Cert: {match['cert_match']:.2f})")
            else:
                response.append("  No available pilots found")
            
            response.append("\nDRONES (Top 5):")
            if drone_matches:
                for i, match in enumerate(drone_matches, 1):
                    response.append(f"{i}. {match['drone_id']} - {match['model']}")
                    response.append(f"   Capabilities: {match['capabilities']}")
                    response.append(f"   Location: {match['location']}")
                    response.append(f"   Match Score: {match['overall_score']:.2f}")
            else:
                response.append("  No available drones found")
            
            return "\n".join(response)
            
        except Exception as e:
            return f"Error finding matches: {str(e)}"


class ProposeReassignmentTool(BaseTool):
    name = "propose_reassignment"
    description = """For urgent missions, propose reassignments by identifying lower-priority 
    missions that could be delayed. Shows trade-offs and requires user confirmation. 
    Use this when urgent missions need resources that are currently unavailable."""
    args_schema: Type[BaseModel] = ProposeReassignmentInput
    
    def _run(self, mission_id: str) -> str:
        try:
            sheets = get_sheets_manager()
            pilots_df = sheets.read_pilots()
            drones_df = sheets.read_drones()
            missions_df = sheets.read_missions()
            
            # Get suggestions
            suggestions = suggest_reassignments(mission_id, missions_df, pilots_df, drones_df, top_n=3)
            
            if not suggestions:
                return f"No reassignment options found for mission {mission_id}. All resources are on equal or higher priority missions."
            
            response = [f"🔄 REASSIGNMENT OPTIONS for Urgent Mission {mission_id}:\n"]
            
            for i, suggestion in enumerate(suggestions, 1):
                response.append(f"Option {i}:")
                response.append(f"  Trade-off: {suggestion['trade_off']}")
                response.append(f"  Pilot: {suggestion['pilot_id']} - {suggestion['pilot_name']}")
                response.append(f"    • Skills: {suggestion['pilot_skills']}")
                response.append(f"    • Match: Skill {suggestion['skill_match']:.2f}, Cert {suggestion['cert_match']:.2f}")
                
                if suggestion['drone']:
                    drone = suggestion['drone']
                    response.append(f"  Drone: {drone['drone_id']} - {drone['model']}")
                    response.append(f"    • Capabilities: {drone['capabilities']}")
                    response.append(f"    • Match: {drone['capability_match']:.2f}")
                
                response.append(f"  Impact: Delays '{suggestion['current_mission']['client']}' project")
                response.append(f"          ({suggestion['current_mission']['start_date']} to {suggestion['current_mission']['end_date']})")
                response.append("")
            
            response.append("⚠️  Note: These are suggestions only. User confirmation required before executing reassignment.")
            response.append("To execute, update the pilot status to Available, then assign to the urgent mission.")
            
            return "\n".join(response)
            
        except Exception as e:
            return f"Error proposing reassignment: {str(e)}"


# Export tools list
def get_coordinator_tools():
    """Get all tools for the coordinator agent"""
    return [
        QueryPilotsTool(),
        QueryDronesTool(),
        QueryMissionsTool(),
        UpdatePilotStatusTool(),
        UpdateDroneStatusTool(),
        AssignResourcesTool(),
        FindMatchesTool(),
        ProposeReassignmentTool()
    ]
