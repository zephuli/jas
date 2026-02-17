# JAS User Guide

## Table of Contents

- [Getting Started](#getting-started)
- [Core Concepts](#core-concepts)
- [Using the TUI](#using-the-tui)
- [CLI Commands](#cli-commands)
- [Configuration](#configuration)
- [Workflows](#workflows)

## Getting Started

### Installation

```bash
# Initialize the database and notes directory
python3 -m jas init

# Create example configuration file
python3 -m jas config --create-example

# Launch the TUI
python3 -m jas run
```

### First Steps

1. **Create your first epic**: Press `e` to go to Epics, then press `n` to create a new epic
2. **Add some tasks**: Press `t` to go to Tasks, then press `n` to create tasks
3. **Get a recommendation**: Press `m` to open Time Manager, then click "Get Recommendation"

## Core Concepts

### Epics

Epics are long-running projects that may span weeks, months, or years. Each epic has:
- **Title**: Name of the project
- **Description**: Detailed description
- **Status**: active, paused, completed, or archived
- **Current Goal**: What you're currently working towards
- **Notes**: Associated markdown notes

### Tasks

Tasks are discrete work items with priority levels:
- **P0**: Critical priority (highest)
- **P1**: High priority
- **P2**: Medium priority
- **P3**: Low priority

Task statuses:
- `todo`: Not started
- `in_progress`: Currently working on
- `blocked`: Cannot proceed
- `done`: Completed
- `cancelled`: No longer needed

### Notes

Notes are markdown files stored in a directory structure:
```
~/jas-notes/
├── epics/{epic_id}/notes/
├── tasks/{task_id}/
├── calendar/{event_uid}/
└── standalone/
```

Notes can be associated with epics, tasks, or calendar events, or exist standalone.

### Time Manager

The Time Manager provides intelligent task recommendations based on priority:

1. **Meetings from calendar** (highest priority)
2. **P0 tasks** (critical)
3. **Current epic work**
4. **P1 tasks** (high priority)
5. **Break** (if nothing urgent)

## Using the TUI

### Navigation

Global keyboard shortcuts:
- `d`: Dashboard
- `e`: Epics
- `t`: Tasks
- `c`: Calendar
- `m`: Time Manager
- `q`: Quit
- `Esc`: Go back

### Dashboard

The dashboard shows:
- Current time
- Active epics summary
- High priority tasks (P0, P1)
- Upcoming calendar events (24h)
- Current time session status

Press `r` to refresh the dashboard.

### Epics Screen

**List View:**
- `n`: Create new epic
- `r`: Refresh list
- `f`: Cycle through filters (active/paused/completed/all)
- Click or select an epic to view details

**Detail View:**
- `e`: Edit epic
- `n`: Add note
- `d`: Delete epic

**Edit View:**
- Type title, description, and goal
- Click status buttons to change status
- `Ctrl+S` or click "Save" to save
- `Esc` to cancel

### Tasks Screen

**List View:**
- `n`: Create new task
- `r`: Refresh list
- Filter buttons: Todo, In Progress, Done, All
- Tasks are grouped by priority (P0, P1, P2, P3)

**Detail View:**
- `e`: Edit task
- `s`: Cycle through statuses (todo → in_progress → blocked → done → cancelled)
- `n`: Add note
- `d`: Delete task

**Edit View:**
- Type title and description
- Click priority buttons (P0-P3)
- Click status buttons
- `Ctrl+S` or click "Save" to save

### Calendar Screen

**Day View:**
- `Left/Right Arrow`: Navigate days
- Click "Today" to jump to today
- `s`: Sync calendar from configured sources
- `r`: Refresh view
- Click event to view details

**Event Detail:**
- View event details
- `n`: Add note to event

### Time Manager Screen

**Features:**
- View current session with progress bar
- Get intelligent work recommendations
- Start/stop sessions
- View session history

**Workflow:**
1. Click "Get Recommendation" to see what to work on
2. Click "Start Session" to begin work
3. Work for the recommended duration
4. Click "Complete Session" when done
5. Add optional notes about what you accomplished

**Keyboard shortcuts:**
- `r`: Get recommendation
- `s`: Start session
- `c`: Complete session

## CLI Commands

### Basic Commands

```bash
# Initialize JAS
jas init

# Launch TUI
jas run

# Show version
jas version
```

### Task Management

```bash
# List all tasks
jas tasks

# List P0 tasks only
jas tasks -p 0

# List tasks by status
jas tasks -s todo
jas tasks -s done
```

### Epic Management

```bash
# List active epics
jas epics
```

### Time Management

```bash
# Get work recommendation
jas recommend

# Sync calendar
jas sync-calendar
```

### Analytics

```bash
# Show productivity stats (last 7 days)
jas stats

# Show stats for last 30 days
jas stats --days 30
```

### Search

```bash
# Search across all content
jas search "bug fix"
jas search "authentication"
```

### Data Export

```bash
# Export to JSON
jas export

# Export to CSV
jas export -f csv

# Export to specific location
jas export -o ~/backups/jas_backup.json
```

### Configuration

```bash
# Show current configuration
jas config

# Create example config file
jas config --create-example
```

## Configuration

Configuration file: `~/.config/jas/config.toml`

### Example Configuration

```toml
[database]
path = "~/.local/share/jas/jas.db"

[notes]
directory = "~/jas-notes"
editor = "vim"  # or "nano", "emacs", "code", etc.

[calendar]
ical_sources = [
    "~/.local/share/calendars/personal.ics",
    "https://calendar.example.com/feed.ics"
]
sync_interval_minutes = 15

[time_manager]
session_duration_minutes = 30
break_duration_minutes = 5
meeting_warning_minutes = 10

[notifications]
enabled = true
sound = true
```

### Configuration Options

**database.path**: Location of SQLite database
**notes.directory**: Where notes are stored
**notes.editor**: Editor command for editing notes

**calendar.ical_sources**: List of iCal file paths or URLs
**calendar.sync_interval_minutes**: How often to sync (for future auto-sync)

**time_manager.session_duration_minutes**: Default work session length
**time_manager.break_duration_minutes**: Default break length
**time_manager.meeting_warning_minutes**: Warn this many minutes before meetings

**notifications.enabled**: Enable/disable desktop notifications
**notifications.sound**: Enable/disable notification sounds

## Workflows

### Daily Workflow

1. **Start the day**:
   - Launch JAS: `jas run`
   - Check Dashboard for overview
   - Review upcoming calendar events

2. **Plan work**:
   - Check high-priority tasks (P0, P1)
   - Review active epics
   - Get recommendation from Time Manager

3. **Execute work**:
   - Start time session
   - Work for 30 minutes
   - Complete session with notes
   - Repeat

4. **Track progress**:
   - Update task statuses
   - Add notes to capture learnings
   - Review stats: `jas stats`

### Weekly Planning

1. **Review last week**:
   ```bash
   jas stats --days 7
   ```

2. **Update epics**:
   - Mark completed goals as achieved
   - Set new current goals
   - Archive completed epics

3. **Plan tasks**:
   - Create tasks for the week
   - Set appropriate priorities
   - Link tasks to epics

4. **Calendar review**:
   - Sync calendar: `jas sync-calendar`
   - Block focus time
   - Note meeting-heavy days

### Task Management Workflow

1. **Capture**:
   - Create task immediately when identified
   - Set priority (P0 for urgent, P1 for important)
   - Add description with context

2. **Prioritize**:
   - P0: Must be done today/this week
   - P1: Important, should be done soon
   - P2: Nice to have
   - P3: Someday/maybe

3. **Execute**:
   - Use Time Manager recommendations
   - Update status: todo → in_progress → done
   - Add notes about implementation

4. **Complete**:
   - Mark as done
   - Add completion notes
   - Link to relevant epic if applicable

### Epic Management Workflow

1. **Start Epic**:
   - Create epic with clear title
   - Write description of overall goal
   - Set initial current goal
   - Status: active

2. **Work on Epic**:
   - Create tasks for epic
   - Update current goal as you progress
   - Add notes regularly
   - Let Time Manager recommend epic work

3. **Complete Epic**:
   - Ensure all tasks are done
   - Add final notes/retrospective
   - Status: completed
   - Later archive if desired

## Tips & Best Practices

### Priority Guidelines

- **P0**: Urgent and important (fires, blockers, deadlines)
- **P1**: Important but not urgent (key features, significant improvements)
- **P2**: Nice to have (minor improvements, tech debt)
- **P3**: Someday/maybe (ideas, research topics)

### Note-Taking

- Add notes during/after work sessions
- Capture decisions, learnings, and context
- Use markdown for formatting
- Link to related tasks/epics

### Time Management

- Use 30-minute sessions (pomodoro-style)
- Take breaks between sessions
- Trust the recommendation system
- Track actual time for better planning

### Calendar Integration

- Keep calendar synced for accurate recommendations
- Block focus time for deep work
- Set appropriate meeting warning time

## Troubleshooting

### Common Issues

**Notes won't open:**
- Check `notes.editor` in config
- Ensure editor is installed and in PATH
- Try: `jas config` to see current editor

**Calendar sync fails:**
- Verify iCal file paths exist
- Check file permissions
- For URL sources, verify network access

**Database locked:**
- Close other JAS instances
- Check for stale lock files
- Restart application

**Notifications not working:**
- Linux: Install `notify-send` (libnotify)
- macOS: Should work out of the box
- Check `notifications.enabled` in config

## Advanced Features

### Searching

Use the search command to find content quickly:
```bash
jas search "authentication"
```

Or use the search in TUI (future feature).

### Exporting Data

Regularly back up your data:
```bash
# Weekly backup
jas export -o ~/backups/jas_$(date +%Y%m%d).json
```

### Analytics

Track your productivity:
```bash
# Daily review
jas stats --days 1

# Weekly review
jas stats --days 7

# Monthly review
jas stats --days 30
```

## Keyboard Reference

### Global (All Screens)
- `d`: Dashboard
- `e`: Epics
- `t`: Tasks
- `c`: Calendar
- `m`: Time Manager
- `q`: Quit
- `Esc`: Back

### List Screens
- `n`: New item
- `r`: Refresh
- `f`: Filter (where applicable)
- `Arrow Keys/Mouse`: Navigate

### Detail Screens
- `e`: Edit
- `n`: Add note
- `d`: Delete
- `s`: Change status (tasks)

### Edit Screens
- `Ctrl+S`: Save
- `Esc`: Cancel

### Time Manager
- `r`: Get recommendation
- `s`: Start session
- `c`: Complete session

---

For more information, see:
- README.md - Installation and quick start
- IMPLEMENTATION_PLAN.md - Technical architecture
- CLAUDE.md - Project overview
