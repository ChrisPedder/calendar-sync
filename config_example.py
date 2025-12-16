# Configuration Options for Advanced Users
# Copy this to config.py and modify as needed

# Date range for export (in days)
EXPORT_DAYS_BACK = 365    # Export events from 1 year ago
EXPORT_DAYS_FORWARD = 730  # Export events up to 2 years in future

# File paths
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.pickle'
OUTPUT_DIR = 'exported_calendars'

# Calendar filtering
# Set to None to export all calendars, or provide a list of calendar names
CALENDAR_NAMES_TO_EXPORT = None  
# Example: ['Work', 'Personal', 'Family']

# Event filtering
INCLUDE_CANCELLED_EVENTS = False  # Set to True to include cancelled events
INCLUDE_PRIVATE_EVENTS = True     # Set to False to skip private events

# File naming
SAFE_FILENAME = True  # Remove special characters from filenames

# Notes:
# - If you modify EXPORT_DAYS_BACK/FORWARD, you'll need to edit the script
#   to read these values (they're currently hardcoded)
# - Calendar filtering by name would require additional script modifications
# - These settings are meant as documentation of what's possible
