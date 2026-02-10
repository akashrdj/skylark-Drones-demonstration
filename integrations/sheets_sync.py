"""
Google Sheets integration module for 2-way sync
Handles reading from and writing to Google Sheets with caching
"""
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import streamlit as st
from config import Config


class SheetsManager:
    """Manages Google Sheets integration with caching"""
    
    def __init__(self):
        """Initialize Google Sheets client"""
        self.client = None
        self.cache = {}
        self.cache_timestamps = {}
        self._connect()
    
    def _connect(self):
        """Establish connection to Google Sheets"""
        try:
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                Config.GOOGLE_CREDENTIALS_FILE,
                scope
            )
            self.client = gspread.authorize(creds)
            
        except Exception as e:
            raise Exception(f"Failed to connect to Google Sheets: {str(e)}")
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache_timestamps:
            return False
        
        elapsed = datetime.now() - self.cache_timestamps[cache_key]
        return elapsed.total_seconds() < Config.SHEETS_CACHE_TTL
    
    def _read_sheet(self, sheet_id: str, sheet_name: str, cache_key: str) -> pd.DataFrame:
        """Generic method to read a sheet with caching"""
        # Check cache first
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key].copy()
        
        try:
            # Open the sheet
            spreadsheet = self.client.open_by_key(sheet_id)
            worksheet = spreadsheet.worksheet(sheet_name)
            
            # Get all values
            data = worksheet.get_all_records()
            df = pd.DataFrame(data)
            
            # Cache the data
            self.cache[cache_key] = df
            self.cache_timestamps[cache_key] = datetime.now()
            
            return df.copy()
            
        except Exception as e:
            raise Exception(f"Failed to read sheet {cache_key}: {str(e)}")
    
    def read_pilots(self) -> pd.DataFrame:
        """Read pilot roster from Google Sheets"""
        return self._read_sheet(
            Config.PILOT_ROSTER_SHEET_ID,
            Config.PILOT_ROSTER_SHEET_NAME,
            'pilots'
        )
    
    def read_drones(self) -> pd.DataFrame:
        """Read drone fleet from Google Sheets"""
        return self._read_sheet(
            Config.DRONE_FLEET_SHEET_ID,
            Config.DRONE_FLEET_SHEET_NAME,
            'drones'
        )
    
    def read_missions(self) -> pd.DataFrame:
        """Read missions from Google Sheets"""
        return self._read_sheet(
            Config.MISSIONS_SHEET_ID,
            Config.MISSIONS_SHEET_NAME,
            'missions'
        )
    
    def update_pilot_status(self, pilot_id: str, status: str, available_from: Optional[str] = None) -> bool:
        """
        Update pilot status in Google Sheets
        
        Args:
            pilot_id: Pilot identifier (e.g., 'P001')
            status: New status (Available, On Leave, Assigned)
            available_from: Optional availability date
            
        Returns:
            bool: True if successful
        """
        try:
            spreadsheet = self.client.open_by_key(Config.PILOT_ROSTER_SHEET_ID)
            worksheet = spreadsheet.worksheet(Config.PILOT_ROSTER_SHEET_NAME)
            
            # Find the pilot row
            cell = worksheet.find(pilot_id)
            if not cell:
                raise ValueError(f"Pilot {pilot_id} not found")
            
            row_num = cell.row
            
            # Get header row to find column indices
            headers = worksheet.row_values(1)
            status_col = headers.index('status') + 1
            
            # Update status
            worksheet.update_cell(row_num, status_col, status)
            
            # Update available_from if provided
            if available_from and 'available_from' in headers:
                available_col = headers.index('available_from') + 1
                worksheet.update_cell(row_num, available_col, available_from)
            
            # Invalidate cache
            if 'pilots' in self.cache:
                del self.cache['pilots']
                del self.cache_timestamps['pilots']
            
            return True
            
        except Exception as e:
            raise Exception(f"Failed to update pilot status: {str(e)}")
    
    def update_drone_status(self, drone_id: str, status: str, current_assignment: Optional[str] = None) -> bool:
        """
        Update drone status in Google Sheets
        
        Args:
            drone_id: Drone identifier (e.g., 'D001')
            status: New status (Available, Deployed, Maintenance)
            current_assignment: Optional current assignment/mission ID
            
        Returns:
            bool: True if successful
        """
        try:
            spreadsheet = self.client.open_by_key(Config.DRONE_FLEET_SHEET_ID)
            worksheet = spreadsheet.worksheet(Config.DRONE_FLEET_SHEET_NAME)
            
            # Find the drone row
            cell = worksheet.find(drone_id)
            if not cell:
                raise ValueError(f"Drone {drone_id} not found")
            
            row_num = cell.row
            
            # Get header row to find column indices
            headers = worksheet.row_values(1)
            status_col = headers.index('status') + 1
            
            # Update status
            worksheet.update_cell(row_num, status_col, status)
            
            # Update current_assignment if provided
            if current_assignment is not None and 'current_assignment' in headers:
                assignment_col = headers.index('current_assignment') + 1
                worksheet.update_cell(row_num, assignment_col, current_assignment)
            
            # Invalidate cache
            if 'drones' in self.cache:
                del self.cache['drones']
                del self.cache_timestamps['drones']
            
            return True
            
        except Exception as e:
            raise Exception(f"Failed to update drone status: {str(e)}")
    
    def update_pilot_assignment(self, pilot_id: str, mission_id: str) -> bool:
        """
        Assign pilot to a mission
        
        Args:
            pilot_id: Pilot identifier
            mission_id: Mission/project identifier
            
        Returns:
            bool: True if successful
        """
        try:
            spreadsheet = self.client.open_by_key(Config.PILOT_ROSTER_SHEET_ID)
            worksheet = spreadsheet.worksheet(Config.PILOT_ROSTER_SHEET_NAME)
            
            # Find the pilot row
            cell = worksheet.find(pilot_id)
            if not cell:
                raise ValueError(f"Pilot {pilot_id} not found")
            
            row_num = cell.row
            
            # Get header row
            headers = worksheet.row_values(1)
            
            # Update current_assignment
            if 'current_assignment' in headers:
                assignment_col = headers.index('current_assignment') + 1
                worksheet.update_cell(row_num, assignment_col, mission_id)
            
            # Update status to Assigned
            status_col = headers.index('status') + 1
            worksheet.update_cell(row_num, status_col, 'Assigned')
            
            # Invalidate cache
            if 'pilots' in self.cache:
                del self.cache['pilots']
                del self.cache_timestamps['pilots']
            
            return True
            
        except Exception as e:
            raise Exception(f"Failed to update pilot assignment: {str(e)}")
    
    def clear_cache(self):
        """Clear all cached data"""
        self.cache = {}
        self.cache_timestamps = {}


# Singleton instance for reuse
_sheets_manager = None

def get_sheets_manager() -> SheetsManager:
    """Get or create SheetsManager singleton"""
    global _sheets_manager
    if _sheets_manager is None:
        _sheets_manager = SheetsManager()
    return _sheets_manager
