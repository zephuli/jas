# JAS - Personal Productivity System

A comprehensive personal time management, task management, and productivity tool with an intuitive TUI (Text User Interface).

## Features

### 📋 Task Management
- Priority-based tasks (P0-P3)
- Multiple status tracking (todo, in_progress, blocked, done, cancelled)
- Task descriptions and notes
- Link tasks to epics

### 🎯 Epic System
- Manage long-running projects
- Track current goals and past achievements
- Organize tasks within epics
- Rich markdown notes

### 📝 Note-Taking
- File-based markdown notes
- Associate notes with epics, tasks, or calendar events
- Integrated with your preferred $EDITOR
- Organized directory structure

### 📅 Calendar Integration
- Import iCal calendar files
- View upcoming meetings and events
- Day/week navigation
- Add notes to calendar events

### ⏱️ Time Manager
- Intelligent task recommendations based on:
  - Current calendar meetings
  - Task priorities (P0 > Epic > P1)
  - Active epic work
- Pomodoro-style work sessions (30 min default)
- Session tracking and history
- Desktop notifications

### 📊 Analytics & Reporting
- Productivity statistics
- Task completion rates
- Time spent by epic/type
- Session history

### 🔍 Search & Export
- Full-text search across tasks, epics, and notes
- Export data to JSON or CSV
- Data backup functionality

## Installation

### Requirements
- Python 3.10+
- Linux/macOS/Windows (WSL)

### On NixOS

```bash
# Enter development environment with dependencies
nix-shell -p python3Packages.textual python3Packages.icalendar python3Packages.python-dateutil python3Packages.click

# Initialize JAS
python3 -m jas init

# Create configuration
python3 -m jas config --create-example

# Run the application
python3 -m jas run
```

### On Other Systems

```bash
# Install dependencies
pip install textual icalendar python-dateutil click

# Initialize JAS
python3 -m jas init

# Create configuration
python3 -m jas config --create-example

# Run the application
python3 -m jas run
```

## Quick Start

### 1. Initialize

```bash
python3 -m jas init
```

This creates:
- Database at `~/.local/share/jas/jas.db`
- Notes directory at `~/jas-notes/`

### 2. Configure (Optional)

```bash
python3 -m jas config --create-example
```

Edit `~/.config/jas/config.toml` to:
- Set your preferred editor
- Add calendar sources
- Customize session durations

### 3. Launch

```bash
python3 -m jas run
```

### 4. Start Using

- Press `e` to create your first epic
- Press `t` to add some tasks
- Press `m` to get a work recommendation
- Press `d` to view the dashboard

## TUI Navigation

### Main Screens
- `d`: Dashboard - Overview of your work
- `e`: Epics - Manage long-term projects
- `t`: Tasks - Manage tasks and priorities
- `c`: Calendar - View calendar events
- `m`: Time Manager - Get recommendations and track sessions
- `q`: Quit

### Common Actions
- `n`: Create new item
- `r`: Refresh
- `Esc`: Go back
- `Ctrl+S`: Save (in edit screens)

## CLI Commands

### Basic Operations

```bash
# Launch TUI
jas run

# List tasks
jas tasks
jas tasks -p 0        # P0 tasks only
jas tasks -s todo     # Todo tasks only

# List epics
jas epics

# Get work recommendation
jas recommend
```

### Analytics

```bash
# Show productivity stats
jas stats
jas stats --days 30   # Last 30 days
```

### Search

```bash
# Search across all content
jas search "bug fix"
```

### Calendar

```bash
# Sync calendar from configured sources
jas sync-calendar
```

### Export

```bash
# Export to JSON (default)
jas export

# Export to CSV
jas export -f csv -o ~/backups/
```

## Configuration

Configuration file: `~/.config/jas/config.toml`

```toml
[database]
path = "~/.local/share/jas/jas.db"

[notes]
directory = "~/jas-notes"
editor = "vim"  # or nano, emacs, code, etc.

[calendar]
ical_sources = [
    "~/.local/share/calendars/personal.ics",
    # "https://calendar.example.com/feed.ics"
]

[time_manager]
session_duration_minutes = 30
meeting_warning_minutes = 10

[notifications]
enabled = true
```

## Project Structure

```
jas/
├── database/          # SQLite database layer
│   ├── schema.py     # Table definitions
│   ├── connection.py # Connection management
│   └── models.py     # Data models (Epic, Task, etc.)
├── notes/            # Notes management
│   ├── manager.py    # File operations
│   └── editor.py     # Editor integration
├── calendar/         # Calendar integration
│   ├── ical_sync.py  # iCal parsing
│   └── event_manager.py
├── time_manager/     # Time management
│   ├── scheduler.py  # Recommendation engine
│   └── notifier.py   # Desktop notifications
├── ui/               # Textual TUI
│   ├── app.py        # Main app
│   └── screens/      # UI screens
└── utils/            # Utilities
    ├── search.py     # Search functionality
    ├── analytics.py  # Reporting
    └── export.py     # Data export
```

## Development

### Run Tests

```bash
# Install dev dependencies
pip install pytest pytest-asyncio

# Run tests
pytest

# Run with coverage
pytest --cov=jas
```

### Code Formatting

```bash
pip install ruff

ruff check .
ruff format .
```

## Implementation Status

- ✅ Phase 1: Foundation (Database, Notes, Config)
- ✅ Phase 2: Basic UI (Epics, Tasks, Dashboard)
- ✅ Phase 3: Calendar Integration
- ✅ Phase 4: Time Manager
- ✅ Phase 5: Search, Analytics, Export

## Documentation

- [USER_GUIDE.md](USER_GUIDE.md) - Comprehensive user guide
- [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) - Technical architecture and design
- [REQUIREMENTS.md](REQUIREMENTS.md) - Original requirements
- [CLAUDE.md](CLAUDE.md) - Project overview for Claude Code

## Tips

### Task Priorities
- **P0**: Critical/urgent - must be done now
- **P1**: Important - should be done soon
- **P2**: Medium priority - nice to have
- **P3**: Low priority - someday/maybe

### Time Manager Workflow
1. Press `m` to open Time Manager
2. Click "Get Recommendation" to see what to work on
3. Click "Start Session" to begin
4. Work for 30 minutes
5. Click "Complete Session" and add notes
6. Repeat!

### Notes
- Notes are stored as markdown files in `~/jas-notes/`
- Set your preferred editor in config
- Notes can be associated with epics, tasks, or calendar events

## License

Personal project - not for distribution.

## Version

JAS v0.1.0 - Complete Implementation

---

Built with ❤️ using [Textual](https://textual.textualize.io)
