"""
Validation logic for conflict detection and edge case handling
"""
import pandas as pd
from datetime import datetime
from typing import List, Dict, Tuple, Optional


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse date string to datetime object"""
    if not date_str or pd.isna(date_str) or date_str == '':
        return None
    try:
        return datetime.strptime(str(date_str), '%Y-%m-%d')
    except:
        try:
            return datetime.strptime(str(date_str), '%d/%m/%Y')
        except:
            return None


def dates_overlap(start1: str, end1: str, start2: str, end2: str) -> bool:
    """Check if two date ranges overlap"""
    s1 = parse_date(start1)
    e1 = parse_date(end1)
    s2 = parse_date(start2)
    e2 = parse_date(end2)
    
    if not all([s1, e1, s2, e2]):
        return False
    
    # Check if ranges overlap
    return s1 <= e2 and s2 <= e1


def detect_pilot_double_booking(
    pilot_id: str,
    mission_start: str,
    mission_end: str,
    pilots_df: pd.DataFrame,
    missions_df: pd.DataFrame
) -> Tuple[bool, Optional[str]]:
    """
    Detect if pilot is double-booked for given date range
    
    Args:
        pilot_id: Pilot identifier
        mission_start: Mission start date (YYYY-MM-DD)
        mission_end: Mission end date (YYYY-MM-DD)
        pilots_df: Pilots DataFrame
        missions_df: Missions DataFrame
    
    Returns:
        Tuple of (is_conflict, conflict_message)
    """
    # Get pilot's current assignment
    pilot_row = pilots_df[pilots_df['pilot_id'] == pilot_id]
    if pilot_row.empty:
        return False, None
    
    current_assignment = pilot_row['current_assignment'].values[0]
    
    if not current_assignment or pd.isna(current_assignment) or current_assignment == '':
        return False, None
    
    # Get the mission details of current assignment
    assigned_mission = missions_df[missions_df['project_id'] == current_assignment]
    if assigned_mission.empty:
        return False, None
    
    existing_start = assigned_mission['start_date'].values[0]
    existing_end = assigned_mission['end_date'].values[0]
    
    # Check for overlap
    if dates_overlap(mission_start, mission_end, existing_start, existing_end):
        return True, f"Pilot {pilot_id} is already assigned to {current_assignment} from {existing_start} to {existing_end}"
    
    return False, None


def detect_drone_double_booking(
    drone_id: str,
    mission_start: str,
    mission_end: str,
    drones_df: pd.DataFrame,
    missions_df: pd.DataFrame
) -> Tuple[bool, Optional[str]]:
    """
    Detect if drone is double-booked for given date range
    
    Args:
        drone_id: Drone identifier
        mission_start: Mission start date
        mission_end: Mission end date
        drones_df: Drones DataFrame
        missions_df: Missions DataFrame
    
    Returns:
        Tuple of (is_conflict, conflict_message)
    """
    # Get drone's current assignment
    drone_row = drones_df[drones_df['drone_id'] == drone_id]
    if drone_row.empty:
        return False, None
    
    current_assignment = drone_row['current_assignment'].values[0]
    
    if not current_assignment or pd.isna(current_assignment) or current_assignment == '':
        return False, None
    
    # Get the mission details of current assignment
    assigned_mission = missions_df[missions_df['project_id'] == current_assignment]
    if assigned_mission.empty:
        return False, None
    
    existing_start = assigned_mission['start_date'].values[0]
    existing_end = assigned_mission['end_date'].values[0]
    
    # Check for overlap
    if dates_overlap(mission_start, mission_end, existing_start, existing_end):
        return True, f"Drone {drone_id} is already assigned to {current_assignment} from {existing_start} to {existing_end}"
    
    return False, None


def validate_pilot_certifications(
    pilot_row: pd.Series,
    mission_row: pd.Series
) -> Tuple[bool, Optional[str]]:
    """
    Check if pilot has required certifications for mission
    
    Args:
        pilot_row: Pilot data from DataFrame
        mission_row: Mission data from DataFrame
    
    Returns:
        Tuple of (is_valid, warning_message)
    """
    pilot_certs = str(pilot_row.get('certifications', '')).split(',')
    pilot_certs = [c.strip() for c in pilot_certs if c.strip()]
    
    required_certs = str(mission_row.get('required_certs', '')).split(',')
    required_certs = [c.strip() for c in required_certs if c.strip()]
    
    if not required_certs or required_certs == ['']:
        return True, None
    
    missing_certs = [cert for cert in required_certs if cert not in pilot_certs]
    
    if missing_certs:
        return False, f"Pilot {pilot_row['pilot_id']} lacks required certifications: {', '.join(missing_certs)}"
    
    return True, None


def validate_pilot_skills(
    pilot_row: pd.Series,
    mission_row: pd.Series
) -> Tuple[bool, Optional[str]]:
    """
    Check if pilot has required skills for mission
    
    Args:
        pilot_row: Pilot data from DataFrame
        mission_row: Mission data from DataFrame
    
    Returns:
        Tuple of (is_valid, warning_message)
    """
    pilot_skills = str(pilot_row.get('skills', '')).split(',')
    pilot_skills = [s.strip() for s in pilot_skills if s.strip()]
    
    required_skills = str(mission_row.get('required_skills', '')).split(',')
    required_skills = [s.strip() for s in required_skills if s.strip()]
    
    if not required_skills or required_skills == ['']:
        return True, None
    
    missing_skills = [skill for skill in required_skills if skill not in pilot_skills]
    
    if missing_skills:
        return False, f"Pilot {pilot_row['pilot_id']} lacks required skills: {', '.join(missing_skills)}"
    
    return True, None


def check_location_mismatch(
    pilot_location: str,
    drone_location: str
) -> Tuple[bool, Optional[str]]:
    """
    Check if pilot and drone are in different locations
    
    Args:
        pilot_location: Pilot's current location
        drone_location: Drone's current location
    
    Returns:
        Tuple of (is_mismatch, warning_message)
    """
    if not pilot_location or not drone_location:
        return False, None
    
    if pilot_location.strip().lower() != drone_location.strip().lower():
        return True, f"Location mismatch: Pilot in {pilot_location}, Drone in {drone_location}"
    
    return False, None


def check_maintenance_conflict(
    drone_row: pd.Series,
    mission_start: str
) -> Tuple[bool, Optional[str]]:
    """
    Check if drone has maintenance scheduled before mission start
    
    Args:
        drone_row: Drone data from DataFrame
        mission_start: Mission start date
    
    Returns:
        Tuple of (is_conflict, warning_message)
    """
    maintenance_due = drone_row.get('maintenance_due', '')
    
    if not maintenance_due or pd.isna(maintenance_due) or maintenance_due == '':
        return False, None
    
    maintenance_date = parse_date(str(maintenance_due))
    start_date = parse_date(mission_start)
    
    if not maintenance_date or not start_date:
        return False, None
    
    # If maintenance is due before or during mission start
    if maintenance_date <= start_date:
        return True, f"Drone {drone_row['drone_id']} has maintenance due on {maintenance_due}, before mission starts on {mission_start}"
    
    return False, None


def check_drone_status(drone_row: pd.Series) -> Tuple[bool, Optional[str]]:
    """
    Check if drone is available (not in maintenance)
    
    Args:
        drone_row: Drone data from DataFrame
    
    Returns:
        Tuple of (is_available, warning_message)
    """
    status = str(drone_row.get('status', '')).strip().lower()
    
    if status == 'maintenance':
        return False, f"Drone {drone_row['drone_id']} is currently in maintenance"
    
    return True, None


def check_pilot_availability(pilot_row: pd.Series, mission_start: str) -> Tuple[bool, Optional[str]]:
    """
    Check if pilot is available for mission start date
    
    Args:
        pilot_row: Pilot data from DataFrame
        mission_start: Mission start date
    
    Returns:
        Tuple of (is_available, warning_message)
    """
    status = str(pilot_row.get('status', '')).strip()
    
    if status == 'On Leave':
        return False, f"Pilot {pilot_row['pilot_id']} is currently on leave"
    
    available_from = pilot_row.get('available_from', '')
    if available_from and not pd.isna(available_from) and available_from != '':
        avail_date = parse_date(str(available_from))
        start_date = parse_date(mission_start)
        
        if avail_date and start_date and avail_date > start_date:
            return False, f"Pilot {pilot_row['pilot_id']} is not available until {available_from}"
    
    return True, None


def run_all_validations(
    pilot_id: str,
    drone_id: str,
    mission_id: str,
    pilots_df: pd.DataFrame,
    drones_df: pd.DataFrame,
    missions_df: pd.DataFrame
) -> Dict[str, List[str]]:
    """
    Run all validation checks for an assignment
    
    Returns:
        Dict with 'errors' (blocking issues) and 'warnings' (non-blocking issues)
    """
    errors = []
    warnings = []
    
    # Get relevant rows
    pilot_row = pilots_df[pilots_df['pilot_id'] == pilot_id]
    drone_row = drones_df[drones_df['drone_id'] == drone_id]
    mission_row = missions_df[missions_df['project_id'] == mission_id]
    
    if pilot_row.empty:
        errors.append(f"Pilot {pilot_id} not found")
        return {'errors': errors, 'warnings': warnings}
    
    if drone_row.empty:
        errors.append(f"Drone {drone_id} not found")
        return {'errors': errors, 'warnings': warnings}
    
    if mission_row.empty:
        errors.append(f"Mission {mission_id} not found")
        return {'errors': errors, 'warnings': warnings}
    
    pilot_row = pilot_row.iloc[0]
    drone_row = drone_row.iloc[0]
    mission_row = mission_row.iloc[0]
    
    mission_start = mission_row['start_date']
    mission_end = mission_row['end_date']
    
    # Check pilot availability
    is_available, msg = check_pilot_availability(pilot_row, mission_start)
    if not is_available:
        errors.append(msg)
    
    # Check pilot double booking
    is_conflict, msg = detect_pilot_double_booking(pilot_id, mission_start, mission_end, pilots_df, missions_df)
    if is_conflict:
        errors.append(msg)
    
    # Check drone double booking
    is_conflict, msg = detect_drone_double_booking(drone_id, mission_start, mission_end, drones_df, missions_df)
    if is_conflict:
        errors.append(msg)
    
    # Check drone status
    is_available, msg = check_drone_status(drone_row)
    if not is_available:
        errors.append(msg)
    
    # Check maintenance conflict
    is_conflict, msg = check_maintenance_conflict(drone_row, mission_start)
    if is_conflict:
        errors.append(msg)
    
    # Check certifications
    is_valid, msg = validate_pilot_certifications(pilot_row, mission_row)
    if not is_valid:
        warnings.append(msg)  # Cert mismatch is a warning, not blocker
    
    # Check skills
    is_valid, msg = validate_pilot_skills(pilot_row, mission_row)
    if not is_valid:
        warnings.append(msg)  # Skill mismatch is a warning
    
    # Check location mismatch
    is_mismatch, msg = check_location_mismatch(pilot_row['location'], drone_row['location'])
    if is_mismatch:
        warnings.append(msg)  # Location mismatch is a warning
    
    return {'errors': errors, 'warnings': warnings}
