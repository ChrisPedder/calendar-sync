# Google Calendar to HEY Calendar Migration Guide

This guide will help you migrate from Google Calendar to HEY Calendar as your primary calendar system.

## 📋 Overview

### Why Use uv?

This project uses **uv** for dependency management, which provides:
- ⚡ **10-100x faster** than pip for installing packages
- 🔒 **Reliable dependency resolution** with a proper resolver
- 🎯 **Automatic virtual environment** management
- 📦 **Better caching** for faster repeated installs
- ✅ **Compatible** with pip and existing Python tools

Learn more at [astral.sh/uv](https://astral.sh/uv)

### What This Does

1. **One-time migration**: Exports all existing events from Google Calendar to HEY
2. **Ongoing subscription**: Keeps Google Calendar events visible in HEY (read-only)
3. **Future workflow**: Use HEY as your primary calendar for creating new events

### Important Understanding

**HEY Calendar does not have a public API**, which means:
- ✅ You can VIEW Google Calendar events in HEY (via subscription)
- ❌ You CANNOT sync HEY events back to Google Calendar automatically
- ✅ Events you create in HEY will ONLY be in HEY
- ⚠️ If others need to see your calendar, they'll need access to HEY's sharing features

### Architecture After Migration

```
Google Calendar (historical + subscribed calendars)
         ↓ (one-way subscription)
   HEY Calendar (primary calendar)
         ├─ Google events (read-only, via subscription)
         └─ New events (created in HEY)
```

---

## 🚀 Quick Start

### Step 1: One-Time Migration (Export Existing Events)

This step copies all your existing Google Calendar events into HEY.

#### 1.1 Get Google Calendar API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing):
   - Click "Select a project" → "New Project"
   - Name it (e.g., "Calendar Migration")
   - Click "Create"

3. Enable Google Calendar API:
   - Go to "APIs & Services" → "Library"
   - Search for "Google Calendar API"
   - Click "Enable"

4. Create OAuth credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - If prompted, configure OAuth consent screen:
     - Choose "External" (unless you have a Google Workspace)
     - Fill in app name: "Calendar Migration"
     - Add your email as developer contact
     - Add scope: `../auth/calendar.readonly`
     - Click "Save and Continue" through the rest
   - Application type: "Desktop app"
   - Name: "Calendar Export"
   - Click "Create"

5. Download credentials:
   - Click the download icon (⬇️) next to your OAuth client
   - Save as `credentials.json` in the same folder as the script

#### 1.2 Install uv (if not already installed)

`uv` is a fast Python package installer and environment manager. Install it with:

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Alternative (with pip):**
```bash
pip install uv
```

**Verify installation:**
```bash
uv --version
```

#### 1.3 Set Up Virtual Environment and Install Dependencies

```bash
# Create and activate virtual environment with dependencies in one command
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt
```

**Or using pyproject.toml (recommended):**
```bash
uv sync
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

#### 1.4 Run the Migration Script

Make sure your virtual environment is activated:
```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

Then run the script:
```bash
python google_to_hey_migration.py
```

**Alternative (using uv run):**
```bash
# Run directly without activating venv
uv run python google_to_hey_migration.py
```

**What happens:**
- Opens a browser for Google authentication (first time only)
- Downloads all your calendar events
- Creates `.ics` files in `exported_calendars/` folder
- Each calendar becomes one `.ics` file

**Troubleshooting:**
- If browser doesn't open: Copy the URL from terminal and paste in browser
- "Access blocked" error: Your OAuth app needs verification if exporting lots of data
  - For personal use, add yourself as a test user in OAuth consent screen

#### 1.5 Import to HEY Calendar

For each `.ics` file created:

1. Open [HEY Calendar](https://app.hey.com/calendar) or HEY desktop app
2. Click the **HEY menu** (top left, three lines)
3. Scroll down and select **"Import events via ICS"**
4. Upload the `.ics` file
5. Choose which HEY calendar to import to
6. Repeat for each calendar file

**Note:** Import is a one-time operation. These events are now "native" HEY events.

---

### Step 2: Set Up Ongoing Subscription (Keep Google Events Visible)

This makes your Google Calendar events continuously visible in HEY (read-only).

#### 2.1 Get Your Google Calendar Secret Address

For EACH Google Calendar you want to subscribe to:

1. Open [Google Calendar](https://calendar.google.com)
2. Find the calendar in the left sidebar
3. Click the three dots (⋮) → **"Settings and sharing"**
4. Scroll to **"Integrate calendar"** section
5. Under **"Secret address in iCal format"**:
   - Copy the URL (looks like: `https://calendar.google.com/calendar/ical/...`)

⚠️ **Important:** This URL is PRIVATE. Don't share it publicly!

**Can't find it?**
- Your admin may have disabled calendar sharing (work/school accounts)
- Contact your Google Workspace administrator

#### 2.2 Add Subscription to HEY

For each calendar:

1. Open [HEY Calendar](https://app.hey.com/calendar)
2. Click **HEY menu** (top left)
3. Select **"Link calendar"** or **"Subscribe to calendar"**
4. Choose **"Subscribe via URL"**
5. Paste the iCal URL from Google
6. Name the calendar (e.g., "Google - Work Calendar")
7. Choose a color
8. Click **"Subscribe"**

**What happens:**
- HEY will fetch updates from Google Calendar periodically (usually every few hours)
- You'll see Google events in HEY (read-only)
- Changes in Google Calendar will eventually appear in HEY
- You CANNOT edit these events in HEY (they're subscribed, not native)

---

## 📖 Understanding Your New Workflow

### ✅ What Works

**In HEY:**
- Create new events → They live in HEY only
- See Google Calendar events (via subscription)
- Edit events you imported from Google (they're now HEY events)
- Use all HEY features (habits, journal, time tracking, etc.)

**In Google Calendar:**
- Still see your old events
- Subscribed calendars you added (if any) still work
- Can use for backward compatibility if needed

### ❌ Limitations

**Events created in HEY:**
- Will NOT appear in Google Calendar
- Will NOT sync to iOS/Android calendar apps (unless you use HEY's mobile app)
- Will NOT be visible to people who have access to your Google Calendar

**Subscribed Google events in HEY:**
- Read-only (can't edit in HEY)
- May have delayed updates (not real-time)
- Deleting them in Google Calendar will eventually remove them from HEY

### 🤔 Should I Keep Creating Events in Google?

**Option A: HEY-First (Recommended if going all-in)**
- ✅ Create ALL new events in HEY
- ✅ Use HEY Calendar exclusively
- ⚠️ Share HEY calendar links with others when needed
- ⚠️ Others can't add you to Google Calendar invites (or you handle them manually)

**Option B: Hybrid Approach**
- Use Google Calendar for events with other people (meetings, shared calendars)
- Use HEY Calendar for personal events
- Subscribe to Google Calendar in HEY to see everything in one place

**Option C: Google-Primary with HEY View**
- Keep creating events in Google Calendar
- View them in HEY via subscription
- Benefit: Interoperability with others
- Downside: Don't get full HEY features (can't use habits, time tracking on subscribed events)

---

## 🔧 Advanced Configuration

### Change Export Date Range

Edit `google_to_hey_migration.py` around line 368:

```python
# Default: 1 year back, 2 years forward
time_min = datetime.utcnow() - timedelta(days=365)  # Start date
time_max = datetime.utcnow() + timedelta(days=730)  # End date
```

Example - Export ALL historical events:
```python
time_min = datetime(2000, 1, 1)  # From year 2000
time_max = datetime.utcnow() + timedelta(days=730)
```

### Video Conference Links

The script preserves Google Meet links and other video conference URLs:
- Added to event description
- Set as event URL (when supported)
- HEY will display these as clickable links

### Recurring Events

Recurring events are fully supported:
- The script exports the recurrence rules
- HEY will understand and display repeating events correctly
- Future instances are automatically generated

### Multiple Calendars

The script automatically:
- Exports each Google Calendar to a separate `.ics` file
- Skips calendars you don't own (like subscribed calendars from others)
- Handles "owner" and "writer" access roles

---

## 🔒 Security & Privacy

### Credentials Storage

- `credentials.json`: Your OAuth app credentials (not your password)
- `token.pickle`: Refresh token for API access
- Both files should be kept private and secure
- Delete `token.pickle` to force re-authentication

### Google Calendar Access

The script uses **read-only** access:
- Can read events, never modify or delete
- Uses OAuth 2.0 (most secure method)
- You can revoke access anytime in [Google Account Settings](https://myaccount.google.com/permissions)

### iCal Secret URLs

When you share your Google Calendar's secret iCal URL with HEY:
- Anyone with this URL can read your calendar
- Don't post it publicly or share with untrusted parties
- You can reset the URL in Google Calendar settings if compromised

---

## 🐛 Troubleshooting

### "uv: command not found"

Install uv first:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or use pip as a fallback:
```bash
pip install uv
```

### Virtual Environment Issues

If you encounter module import errors, ensure the virtual environment is activated:
```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

You can verify which Python is being used:
```bash
which python  # On Windows: where python
```

### "credentials.json not found"

You need to download OAuth credentials from Google Cloud Console (see Step 1.1).

### "Access blocked: This app's request is invalid"

Your OAuth app needs to be verified. For personal use:
1. Go to OAuth consent screen in Google Cloud Console
2. Add yourself as a "Test user"
3. Re-run the script

### "Quota exceeded"

Google Calendar API has limits:
- Default: 1,000,000 queries/day (very generous)
- Usually not hit unless exporting huge numbers of events
- Wait 24 hours or request quota increase

### Events Don't Appear in HEY After Import

- Check that you selected the correct HEY calendar during import
- Try refreshing HEY Calendar (Cmd/Ctrl + R)
- Verify the `.ics` file has content (open in text editor)

### Subscription Not Updating

- HEY updates subscribed calendars every few hours (not real-time)
- Force refresh: Remove and re-add the subscription
- Check that the Google Calendar's iCal URL is still valid

### Missing Conference Links

- Ensure the event in Google Calendar has a video conference attached
- The script adds these to event descriptions and URLs
- HEY displays them as clickable links

---

## 📊 What Gets Migrated

### ✅ Fully Supported

- Event title/summary
- Start and end times (including all-day events)
- Event description
- Location
- Recurring events (with all recurrence rules)
- Attendees and their response status
- Organizer information
- Event status (confirmed, tentative, cancelled)
- Conference/video links (Google Meet, Zoom, etc.)
- Event visibility (public/private)
- Time zone information

### ⚠️ Partially Supported

- **Reminders**: Not in standard iCal format, may not transfer
- **Attachments**: File attachments are not included in ICS export
- **Custom colors**: May not match exactly in HEY

### ❌ Not Supported

- **Tasks/To-dos**: Google Calendar tasks are separate from events
- **Goals**: These are not standard calendar events
- **Out of office**: Special event types that may not transfer
- **Working hours**: Calendar settings, not events

---

## 🔄 Regular Maintenance

### Periodic Export (Optional)

If you continue creating events in Google Calendar and want to periodically migrate them to HEY:

1. Run the script again: `python google_to_hey_migration.py`
2. Adjust date range to only export recent events:
   ```python
   time_min = datetime.utcnow() - timedelta(days=30)  # Last 30 days only
   ```
3. Import the new `.ics` files to HEY
4. **Warning**: This may create duplicates if events were already imported

Better approach: Use the subscription method for ongoing sync (read-only).

---

## 💡 Tips for Success

### Before You Migrate

1. **Clean up your Google Calendar**:
   - Delete old cancelled events
   - Archive completed recurring events
   - Remove spam calendar invites

2. **Understand your needs**:
   - Do you need to share calendars with non-HEY users?
   - Do team members need to schedule meetings with you?
   - Consider keeping Google Calendar for work, HEY for personal

### After Migration

1. **Test the workflow**:
   - Create a test event in HEY
   - Check that subscriptions are updating
   - Verify conference links work

2. **Update email signature**:
   - If you share calendar links, update to HEY links
   - HEY allows calendar sharing with non-users

3. **Mobile apps**:
   - Download HEY Calendar app for iOS/Android
   - Configure notifications in HEY settings

---

## 🆘 Getting Help

### HEY Calendar Support

- Help: https://help.hey.com/category/798-calendar
- Email: support@hey.com
- Feature requests: Use feedback button in HEY app

### Script Issues

If you encounter problems with this migration script:
1. Check that you have Python 3.12+ installed: `python --version`
2. Ensure uv is installed: `uv --version`
3. Verify virtual environment is activated: `which python`
4. Try reinstalling dependencies: `uv sync --reinstall`
5. Ensure `credentials.json` is in the same folder
6. Check Google Cloud Console for API quota/errors

### Common Questions

**Q: Can I use HEY Calendar without HEY email?**  
A: No, HEY Calendar requires a HEY email subscription.

**Q: Can I export events FROM HEY back to Google?**  
A: Not automatically. HEY can export ICS files, but you'd need to import them manually to Google Calendar.

**Q: Will this delete my Google Calendar events?**  
A: No! The script only READS from Google Calendar (read-only access). Your Google Calendar remains unchanged.

**Q: Can I run this on Windows/Mac/Linux?**  
A: Yes! Python is cross-platform. The script works on all operating systems.

**Q: How much does HEY cost?**  
A: HEY is $99/year and includes both email and calendar.

---

## 📝 Summary Checklist

- [ ] Installed uv package manager
- [ ] Downloaded credentials.json from Google Cloud Console
- [ ] Created virtual environment (`uv venv`)
- [ ] Installed dependencies (`uv sync` or `uv pip install -r requirements.txt`)
- [ ] Activated virtual environment
- [ ] Ran migration script (`python google_to_hey_migration.py`)
- [ ] Imported all `.ics` files into HEY Calendar
- [ ] Set up Google Calendar subscription(s) in HEY
- [ ] Tested creating events in HEY
- [ ] Verified video conference links work
- [ ] Updated workflow/processes to use HEY as primary calendar
- [ ] Informed relevant people of calendar changes (if applicable)

---

## 📚 Additional Resources

- [uv - Fast Python Package Manager](https://astral.sh/uv)
- [Google Calendar API Documentation](https://developers.google.com/calendar)
- [HEY Calendar Features](https://www.hey.com/calendar/)
- [iCalendar (ICS) Format Specification](https://tools.ietf.org/html/rfc5545)
- [HEY Calendar Help Center](https://help.hey.com/category/798-calendar)

---

**Good luck with your migration! 🎉**

The HEY Calendar offers a refreshing take on calendaring. Enjoy your new workflow!
