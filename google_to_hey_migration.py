#!/usr/bin/env python3
"""
Google Calendar to HEY Calendar Migration Script
=================================================
This script exports all events from your Google Calendar(s) to ICS files
that can be imported into HEY Calendar.

Requirements:
- Python 3.12+
- Google Calendar API credentials
"""

import os
import pickle
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Dict, Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from icalendar import Calendar, Event as ICalEvent, vText, vCalAddress


# Google Calendar API scope - read-only access
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']


class GoogleCalendarExporter:
    """Exports events from Google Calendar to ICS format."""

    def __init__(self, credentials_file: str = 'credentials.json'):
        """
        Initialize the exporter.

        Args:
            credentials_file: Path to your Google OAuth credentials file
        """
        self.credentials_file = credentials_file
        self.token_file = 'token.pickle'
        self.service = None

    def authenticate(self) -> None:
        """Authenticate with Google Calendar API."""
        creds = None

        # Load existing credentials
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Credentials file '{self.credentials_file}' not found. "
                        "Please download it from Google Cloud Console."
                    )
                print("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save credentials for future use
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('calendar', 'v3', credentials=creds)
        print("✓ Successfully authenticated with Google Calendar")

    def get_calendars(self) -> List[Dict[str, Any]]:
        """
        Get all calendars from the user's account.

        Returns:
            List of calendar dictionaries
        """
        calendars = []
        page_token = None

        while True:
            calendar_list = self.service.calendarList().list(
                pageToken=page_token
            ).execute()

            calendars.extend(calendar_list.get('items', []))
            page_token = calendar_list.get('nextPageToken')

            if not page_token:
                break

        return calendars

    def get_events(
        self,
        calendar_id: str,
        time_min: datetime = None,
        time_max: datetime = None
    ) -> List[Dict[str, Any]]:
        """
        Get all events from a specific calendar.

        Args:
            calendar_id: The calendar ID to fetch events from
            time_min: Start date (defaults to 1 year ago)
            time_max: End date (defaults to 2 years in future)

        Returns:
            List of event dictionaries
        """
        if time_min is None:
            time_min = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=365)
        if time_max is None:
            time_max = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=730)

        events = []
        page_token = None

        print(f"  Fetching events from {time_min.date()} to {time_max.date()}...")

        while True:
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=time_min.isoformat() + 'Z',
                timeMax=time_max.isoformat() + 'Z',
                singleEvents=False,  # Include recurring events
                pageToken=page_token
            ).execute()

            events.extend(events_result.get('items', []))
            page_token = events_result.get('nextPageToken')

            if not page_token:
                break

        return events

    def convert_to_ical(
        self,
        events: List[Dict[str, Any]],
        calendar_name: str
    ) -> Calendar:
        """
        Convert Google Calendar events to iCalendar format.

        Args:
            events: List of Google Calendar event dictionaries
            calendar_name: Name of the calendar

        Returns:
            icalendar.Calendar object
        """
        cal = Calendar()
        cal.add('prodid', '-//Google Calendar to HEY Migration//EN')
        cal.add('version', '2.0')
        cal.add('x-wr-calname', calendar_name)

        for event in events:
            # Skip cancelled events
            if event.get('status') == 'cancelled':
                continue

            ical_event = ICalEvent()

            # Basic event information
            ical_event.add('summary', event.get('summary', 'No Title'))
            ical_event.add('uid', event['id'])

            # Description
            if 'description' in event:
                ical_event.add('description', event['description'])

            # Location
            if 'location' in event:
                ical_event.add('location', event['location'])

            # Start and end times
            start = event.get('start', {})
            end = event.get('end', {})

            # Handle all-day events
            if 'date' in start:
                ical_event.add('dtstart', datetime.fromisoformat(start['date']).date())
                ical_event.add('dtend', datetime.fromisoformat(end['date']).date())
            else:
                # Regular events with time
                ical_event.add('dtstart', datetime.fromisoformat(
                    start['dateTime'].replace('Z', '+00:00')
                ))
                ical_event.add('dtend', datetime.fromisoformat(
                    end['dateTime'].replace('Z', '+00:00')
                ))

            # Created and updated timestamps
            if 'created' in event:
                ical_event.add('created', datetime.fromisoformat(
                    event['created'].replace('Z', '+00:00')
                ))
            if 'updated' in event:
                ical_event.add('last-modified', datetime.fromisoformat(
                    event['updated'].replace('Z', '+00:00')
                ))

            # Organizer
            if 'organizer' in event:
                organizer = vCalAddress(f"MAILTO:{event['organizer'].get('email', '')}")
                organizer.params['cn'] = vText(event['organizer'].get('displayName', ''))
                ical_event.add('organizer', organizer)

            # Attendees
            if 'attendees' in event:
                for attendee in event['attendees']:
                    attendee_addr = vCalAddress(f"MAILTO:{attendee.get('email', '')}")
                    attendee_addr.params['cn'] = vText(attendee.get('displayName', ''))
                    attendee_addr.params['ROLE'] = vText('REQ-PARTICIPANT')

                    # Response status
                    response_status = attendee.get('responseStatus', 'needsAction')
                    status_map = {
                        'accepted': 'ACCEPTED',
                        'declined': 'DECLINED',
                        'tentative': 'TENTATIVE',
                        'needsAction': 'NEEDS-ACTION'
                    }
                    attendee_addr.params['PARTSTAT'] = vText(
                        status_map.get(response_status, 'NEEDS-ACTION')
                    )

                    ical_event.add('attendee', attendee_addr)

            # Conference/video call information
            if 'conferenceData' in event:
                conf_data = event['conferenceData']
                entry_points = conf_data.get('entryPoints', [])

                # Find the main video URL
                for entry in entry_points:
                    if entry.get('entryPointType') == 'video':
                        # Add conference URL to description
                        video_url = entry.get('uri', '')
                        current_desc = ical_event.get('description', '')
                        new_desc = f"{current_desc}\n\nVideo Conference: {video_url}".strip()
                        ical_event['description'] = new_desc

                        # Also add as a conference URL property
                        ical_event.add('url', video_url)
                        break

            # Recurrence rules
            if 'recurrence' in event:
                from icalendar import vRecur
                for rule in event['recurrence']:
                    if rule.startswith('RRULE:'):
                        # Parse the RRULE string into a dictionary format
                        rrule_str = rule.replace('RRULE:', '')
                        try:
                            # Create vRecur object from string
                            rrule = vRecur.from_ical(rrule_str)
                            ical_event.add('rrule', rrule)
                        except Exception as e:
                            print(f"  Warning: Could not parse recurrence rule: {rrule_str}")
                            print(f"  Error: {e}")
                    elif rule.startswith('EXDATE:'):
                        # Handle exception dates
                        exdate_str = rule.replace('EXDATE:', '')
                        try:
                            ical_event.add('exdate', exdate_str)
                        except Exception as e:
                            print(f"  Warning: Could not parse exception date: {exdate_str}")
                            print(f"  Error: {e}")

            # Event status
            status = event.get('status', 'confirmed').upper()
            ical_event.add('status', status)

            # Transparency (show as busy/free)
            transparency = event.get('transparency', 'opaque')
            ical_event.add('transp', transparency.upper())

            # Visibility
            visibility = event.get('visibility', 'default')
            if visibility == 'private':
                ical_event.add('class', 'PRIVATE')
            elif visibility == 'public':
                ical_event.add('class', 'PUBLIC')

            cal.add_component(ical_event)

        return cal

    def export_all_calendars(
        self,
        output_dir: str = 'exported_calendars',
        time_min: datetime = None,
        time_max: datetime = None
    ) -> List[str]:
        """
        Export all calendars to ICS files.

        Args:
            output_dir: Directory to save ICS files
            time_min: Start date for events
            time_max: End date for events

        Returns:
            List of created file paths
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        print("\n" + "="*60)
        print("GOOGLE CALENDAR EXPORT")
        print("="*60)

        # Get all calendars
        calendars = self.get_calendars()
        print(f"\nFound {len(calendars)} calendar(s)")

        exported_files = []

        for calendar in calendars:
            calendar_id = calendar['id']
            calendar_name = calendar.get('summary', 'Unnamed Calendar')

            print(f"\n📅 Processing: {calendar_name}")

            # Skip calendars user doesn't own (like subscribed calendars)
            access_role = calendar.get('accessRole', '')
            if access_role not in ['owner', 'writer']:
                print(f"  ⊘ Skipping (access role: {access_role})")
                continue

            # Get events
            events = self.get_events(calendar_id, time_min, time_max)
            print(f"  Found {len(events)} event(s)")

            if not events:
                print("  ⊘ No events to export")
                continue

            # Convert to iCalendar format
            ical = self.convert_to_ical(events, calendar_name)

            # Create safe filename
            safe_name = "".join(
                c if c.isalnum() or c in (' ', '-', '_') else '_'
                for c in calendar_name
            ).strip()
            filename = output_path / f"{safe_name}.ics"

            # Save to file
            with open(filename, 'wb') as f:
                f.write(ical.to_ical())

            exported_files.append(str(filename))
            print(f"  ✓ Exported to: {filename}")

        return exported_files


def main():
    """Main execution function."""
    print("\n" + "="*60)
    print("GOOGLE CALENDAR TO HEY MIGRATION")
    print("="*60)
    print("\nThis script will export all your Google Calendar events")
    print("to ICS files that can be imported into HEY Calendar.")
    print("\n" + "="*60)

    # Configuration
    credentials_file = 'credentials.json'
    output_dir = 'exported_calendars'

    # Time range (default: 1 year back, 2 years forward)
    time_min = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=365)
    time_max = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=730)

    print(f"\nExport settings:")
    print(f"  • Credentials: {credentials_file}")
    print(f"  • Output directory: {output_dir}")
    print(f"  • Date range: {time_min.date()} to {time_max.date()}")

    input("\nPress Enter to continue...")

    try:
        # Create exporter
        exporter = GoogleCalendarExporter(credentials_file)

        # Authenticate
        exporter.authenticate()

        # Export all calendars
        exported_files = exporter.export_all_calendars(
            output_dir=output_dir,
            time_min=time_min,
            time_max=time_max
        )

        # Summary
        print("\n" + "="*60)
        print("EXPORT COMPLETE!")
        print("="*60)
        print(f"\n✓ Exported {len(exported_files)} calendar file(s):")
        for file in exported_files:
            print(f"  • {file}")

        print("\n" + "="*60)
        print("NEXT STEPS:")
        print("="*60)
        print("\n1. Go to HEY Calendar (app.hey.com or desktop app)")
        print("2. Click the HEY menu (top left)")
        print("3. Select 'Import events via ICS'")
        print("4. Upload each .ics file from the 'exported_calendars' folder")
        print("5. Select which HEY calendar to add events to")
        print("\n" + "="*60)

    except FileNotFoundError as e:
        print(f"\n❌ ERROR: {e}")
        print("\nTo get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Google Calendar API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials.json to this directory")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
