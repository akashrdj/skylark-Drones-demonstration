"""
Matching algorithms for pilot-to-mission assignment and urgent reassignments
"""
import pandas as pd
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from models.validators import (
    parse_date,
    check_pilot_availability,
    check_drone_status,
    validate_pilot_certifications,
    validate_pilot_skills,
    check_location_mismatch,
    check_maintenance_conflict
)


def calculate_skill_match_score(pilot_skills: str, required_skills: str) -> float:
    """
    Calculate skill match score (0.0 to 1.0)
    
    Args:
        pilot_skills: Comma-separated pilot skills
        required_skills: Comma-separated required skills
    
    Returns:
        float: Match score, 1.0 = perfect match
    """
    pilot_skills_list = [s.strip().lower() for s in str(pilot_skills).split(',') if s.strip()]
    required_skills_list = [s.strip().lower() for s in str(required_skills).split(',') if s.strip()]
    
    if not required_skills_list:
        return 1.0
    
    matches = sum(1 for skill in required_skills_list if skill in pilot_skills_list)
    return matches / len(required_skills_list)


def calculate_cert_match_score(pilot_certs: str, required_certs: str) -> float:
    """
    Calculate certification match score (0.0 to 1.0)
    
    Args:
        pilot_certs: Comma-separated pilot certifications
        required_certs: Comma-separated required certifications
    
    Returns:
        float: Match score, 1.0 = perfect match
    """
    pilot_certs_list = [c.strip().lower() for c in str(pilot_certs).split(',') if c.strip()]
    required_certs_list = [c.strip().lower() for c in str(required_certs).split(',') if c.strip()]
    
    if not required_certs_list:
        return 1.0
    
    matches = sum(1 for cert in required_certs_list if cert in pilot_certs_list)
    return matches / len(required_certs_list)


def calculate_capability_match_score(drone_capabilities: str, required_capabilities: str) -> float:
    """
    Calculate drone capability match score
    
    Args:
        drone_capabilities: Comma-separated drone capabilities
        required_capabilities: Comma-separated required capabilities (inferred from mission skills)
    
    Returns:
        float: Match score
    """
    drone_caps = [c.strip().lower() for c in str(drone_capabilities).split(',') if c.strip()]
    
    # Map mission skills to drone capabilities
    skill_to_cap_map = {
        'lidar': 'lidar',
        'mapping': 'rgb',
        'thermal': 'thermal',
        'survey': 'rgb',
        'inspection': 'rgb'
    }
    
    required_caps = []
    for skill in str(required_capabilities).lower().split(','):
        skill = skill.strip()
        if skill in skill_to_cap_map:
            required_caps.append(skill_to_cap_map[skill])
    
    if not required_caps:
        return 1.0
    
    matches = sum(1 for cap in required_caps if cap in drone_caps)
    return matches / len(required_caps) if required_caps else 1.0


def find_available_pilots(
    mission_row: pd.Series,
    pilots_df: pd.DataFrame,
    top_n: int = 5
) -> List[Dict]:
    """
    Find and rank available pilots for a mission
    
    Args:
        mission_row: Mission data
        pilots_df: All pilots DataFrame
        top_n: Number of top matches to return
    
    Returns:
        List of pilot match dictionaries with scores
    """
    mission_start = mission_row['start_date']
    required_skills = mission_row['required_skills']
    required_certs = mission_row['required_certs']
    mission_location = mission_row['location']
    
    matches = []
    
    for idx, pilot in pilots_df.iterrows():
        # Check basic availability
        is_available, _ = check_pilot_availability(pilot, mission_start)
        if not is_available:
            continue
        
        # Skip if already assigned
        if pilot['status'] == 'Assigned':
            continue
        
        # Calculate match scores
        skill_score = calculate_skill_match_score(pilot['skills'], required_skills)
        cert_score = calculate_cert_match_score(pilot['certifications'], required_certs)
        
        # Location bonus
        location_bonus = 0.2 if pilot['location'].strip().lower() == mission_location.strip().lower() else 0
        
        # Overall score (weighted)
        overall_score = (skill_score * 0.4) + (cert_score * 0.4) + location_bonus
        
        matches.append({
            'pilot_id': pilot['pilot_id'],
            'name': pilot['name'],
            'location': pilot['location'],
            'skills': pilot['skills'],
            'certifications': pilot['certifications'],
            'skill_match': skill_score,
            'cert_match': cert_score,
            'overall_score': overall_score
        })
    
    # Sort by overall score
    matches.sort(key=lambda x: x['overall_score'], reverse=True)
    
    return matches[:top_n]


def find_available_drones(
    mission_row: pd.Series,
    drones_df: pd.DataFrame,
    top_n: int = 5
) -> List[Dict]:
    """
    Find and rank available drones for a mission
    
    Args:
        mission_row: Mission data
        drones_df: All drones DataFrame
        top_n: Number of top matches to return
    
    Returns:
        List of drone match dictionaries with scores
    """
    mission_start = mission_row['start_date']
    required_skills = mission_row['required_skills']
    mission_location = mission_row['location']
    
    matches = []
    
    for idx, drone in drones_df.iterrows():
        # Check if available
        is_available, _ = check_drone_status(drone)
        if not is_available:
            continue
        
        # Skip if deployed
        if drone['status'] == 'Deployed':
            continue
        
        # Check maintenance
        has_maintenance, _ = check_maintenance_conflict(drone, mission_start)
        if has_maintenance:
            continue
        
        # Calculate capability match
        capability_score = calculate_capability_match_score(drone['capabilities'], required_skills)
        
        # Location bonus
        location_bonus = 0.2 if drone['location'].strip().lower() == mission_location.strip().lower() else 0
        
        # Overall score
        overall_score = (capability_score * 0.7) + location_bonus
        
        matches.append({
            'drone_id': drone['drone_id'],
            'model': drone['model'],
            'capabilities': drone['capabilities'],
            'location': drone['location'],
            'capability_match': capability_score,
            'overall_score': overall_score
        })
    
    # Sort by overall score
    matches.sort(key=lambda x: x['overall_score'], reverse=True)
    
    return matches[:top_n]


def get_priority_value(priority: str) -> int:
    """Convert priority string to numeric value"""
    priority_map = {
        'urgent': 3,
        'high': 2,
        'standard': 1,
        'low': 0
    }
    return priority_map.get(priority.strip().lower(), 0)


def suggest_reassignments(
    urgent_mission_id: str,
    missions_df: pd.DataFrame,
    pilots_df: pd.DataFrame,
    drones_df: pd.DataFrame,
    top_n: int = 3
) -> List[Dict]:
    """
    Suggest reassignments for an urgent mission by identifying lower-priority
    missions that could be delayed or swapped
    
    Args:
        urgent_mission_id: ID of the urgent mission needing resources
        missions_df: All missions DataFrame
        pilots_df: All pilots DataFrame
        drones_df: All drones DataFrame
        top_n: Number of suggestions to return
    
    Returns:
        List of reassignment suggestions with trade-off analysis
    """
    # Get the urgent mission
    urgent_mission = missions_df[missions_df['project_id'] == urgent_mission_id]
    if urgent_mission.empty:
        return []
    
    urgent_mission = urgent_mission.iloc[0]
    urgent_priority = get_priority_value(urgent_mission['priority'])
    
    suggestions = []
    
    # Find pilots who are assigned to lower-priority missions
    assigned_pilots = pilots_df[pilots_df['status'] == 'Assigned']
    
    for idx, pilot in assigned_pilots.iterrows():
        current_mission_id = pilot['current_assignment']
        if not current_mission_id or pd.isna(current_mission_id):
            continue
        
        current_mission = missions_df[missions_df['project_id'] == current_mission_id]
        if current_mission.empty:
            continue
        
        current_mission = current_mission.iloc[0]
        current_priority = get_priority_value(current_mission['priority'])
        
        # Only suggest if current mission is lower priority
        if current_priority >= urgent_priority:
            continue
        
        # Check if pilot matches urgent mission requirements
        skill_score = calculate_skill_match_score(pilot['skills'], urgent_mission['required_skills'])
        cert_score = calculate_cert_match_score(pilot['certifications'], urgent_mission['required_certs'])
        
        # Must have reasonable match
        if skill_score < 0.5 or cert_score < 0.8:
            continue
        
        # Find drone associated with current mission (if any)
        assigned_drones = drones_df[drones_df['current_assignment'] == current_mission_id]
        drone_info = None
        
        if not assigned_drones.empty:
            drone = assigned_drones.iloc[0]
            capability_score = calculate_capability_match_score(
                drone['capabilities'],
                urgent_mission['required_skills']
            )
            
            if capability_score >= 0.5:
                drone_info = {
                    'drone_id': drone['drone_id'],
                    'model': drone['model'],
                    'capabilities': drone['capabilities'],
                    'capability_match': capability_score
                }
        
        suggestions.append({
            'pilot_id': pilot['pilot_id'],
            'pilot_name': pilot['name'],
            'pilot_skills': pilot['skills'],
            'pilot_certs': pilot['certifications'],
            'skill_match': skill_score,
            'cert_match': cert_score,
            'drone': drone_info,
            'current_mission': {
                'project_id': current_mission_id,
                'client': current_mission['client'],
                'priority': current_mission['priority'],
                'start_date': current_mission['start_date'],
                'end_date': current_mission['end_date']
            },
            'urgent_mission': {
                'project_id': urgent_mission_id,
                'client': urgent_mission['client'],
                'priority': urgent_mission['priority']
            },
            'priority_difference': urgent_priority - current_priority,
            'trade_off': f"Reassigning from {current_mission['client']} ({current_mission['priority']} priority) to {urgent_mission['client']} (urgent priority)"
        })
    
    # Sort by match quality and priority difference
    suggestions.sort(
        key=lambda x: (x['priority_difference'], x['skill_match'], x['cert_match']),
        reverse=True
    )
    
    return suggestions[:top_n]


def score_pilot_match(pilot_row: pd.Series, mission_row: pd.Series) -> float:
    """
    Calculate overall match score for pilot-mission pair
    
    Args:
        pilot_row: Pilot data
        mission_row: Mission data
    
    Returns:
        float: Overall match score (0.0 to 1.0)
    """
    skill_score = calculate_skill_match_score(pilot_row['skills'], mission_row['required_skills'])
    cert_score = calculate_cert_match_score(pilot_row['certifications'], mission_row['required_certs'])
    
    # Location match
    location_match = 1.0 if pilot_row['location'].strip().lower() == mission_row['location'].strip().lower() else 0.5
    
    # Weighted average
    return (skill_score * 0.4) + (cert_score * 0.4) + (location_match * 0.2)
