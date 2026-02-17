# JAS Implementation Plan

## Executive Summary

JAS is a personal productivity system combining task management, project tracking, note-taking, and intelligent time allocation. The system will use a Textual TUI for the interface, SQLite for data persistence, and integrate with iCal for calendar awareness.

## Technical Architecture

### Database Schema

#### Epics Table
```sql
CREATE TABLE epics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL,  -- 'active', 'paused', 'completed', 'archived'
    current_goal TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE epic_goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    epic_id INTEGER NOT NULL,
    goal_text TEXT NOT NULL,
    achieved_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (epic_id) REFERENCES epics(id)
);
```

#### Tasks Table
```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    priority INTEGER NOT NULL,  -- 0 (P0), 1 (P1), 2 (P2), etc.
    status TEXT NOT NULL,  -- 'todo', 'in_progress', 'blocked', 'done', 'cancelled'
    epic_id INTEGER,  -- Optional association with epic
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (epic_id) REFERENCES epics(id)
);
```

#### Notes Association Table
```sql
CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT NOT NULL UNIQUE,  -- Relative path to note file
    title TEXT NOT NULL,
    entity_type TEXT,  -- 'epic', 'task', 'calendar', 'standalone'
    entity_id TEXT,  -- ID of associated entity (or calendar event UID)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Calendar Events Cache
```sql
CREATE TABLE calendar_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_uid TEXT NOT NULL UNIQUE,  -- iCal UID
    title TEXT NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    location TEXT,
    description TEXT,
    last_synced TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Time Manager Sessions
```sql
CREATE TABLE time_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_type TEXT NOT NULL,  -- 'meeting', 'task', 'epic'
    entity_id TEXT,  -- ID or UID of associated entity
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    duration_minutes INTEGER DEFAULT 30,
    completed BOOLEAN DEFAULT FALSE,
    notes TEXT
);
```

### Notes File Structure

```
~/jas-notes/
├── epics/
│   ├── {epic_id}/
│   │   ├── overview.md
│   │   ├── goals/
│   │   │   ├── YYYY-MM-DD-goal-name.md
│   │   └── notes/
│   │       ├── YYYY-MM-DD-note-title.md
├── tasks/
│   ├── {task_id}/
│   │   └── YYYY-MM-DD-note-title.md
├── calendar/
│   ├── {event_uid}/
│   │   └── notes.md
└── standalone/
    ├── YYYY-MM-DD-note-title.md
```

### Application Structure

```
jas/
├── jas/
│   ├── __init__.py
│   ├── __main__.py              # Entry point
│   ├── config.py                # Configuration management
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py        # SQLite connection management
│   │   ├── schema.py            # Schema creation/migration
│   │   └── models.py            # Data models (Epic, Task, Note, etc.)
│   ├── notes/
│   │   ├── __init__.py
│   │   ├── manager.py           # Notes file operations
│   │   └── editor.py            # Integration with $EDITOR
│   ├── calendar/
│   │   ├── __init__.py
│   │   ├── ical_sync.py         # iCal parsing and sync
│   │   └── event_manager.py     # Calendar event operations
│   ├── time_manager/
│   │   ├── __init__.py
│   │   ├── scheduler.py         # Task scheduling logic
│   │   └── notifier.py          # Desktop notifications
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app.py               # Main Textual app
│   │   ├── screens/
│   │   │   ├── __init__.py
│   │   │   ├── dashboard.py    # Main dashboard
│   │   │   ├── epics.py         # Epic list/detail views
│   │   │   ├── tasks.py         # Task list/detail views
│   │   │   ├── calendar.py      # Calendar view
│   │   │   └── time_manager.py  # Time manager interface
│   │   └── widgets/
│   │       ├── __init__.py
│   │       ├── epic_card.py
│   │       ├── task_list.py
│   │       └── timer.py
│   └── utils/
│       ├── __init__.py
│       └── date_helpers.py
├── tests/
│   ├── test_database/
│   ├── test_notes/
│   ├── test_calendar/
│   └── test_time_manager/
├── pyproject.toml
├── README.md
├── REQUIREMENTS.md
├── IMPLEMENTATION_PLAN.md
└── CLAUDE.md
```

## Implementation Phases

### Phase 1: Foundation (Core Infrastructure)
**Goal**: Set up project structure, database, and basic data models

**Tasks**:
1. Initialize Python project with pyproject.toml
   - Add dependencies: textual, icalendar, python-dateutil, sqlite3
   - Set up pytest for testing
   - Configure ruff or black for code formatting

2. Implement database layer
   - Create schema.py with table definitions
   - Implement connection.py with connection pooling and locking
   - Create models.py with Epic, Task, Note, CalendarEvent classes
   - Add migration system for schema updates

3. Implement notes management
   - Create notes directory structure
   - Implement manager.py for file operations (create, read, update, list)
   - Add $EDITOR integration for editing notes
   - Handle note-entity associations

4. Set up testing infrastructure
   - Test fixtures for database
   - Test data generators
   - Integration test helpers

**Deliverables**:
- Working database with schema
- Notes can be created and associated with entities
- Unit tests for core functionality

### Phase 2: Basic UI (Textual TUI)
**Goal**: Create navigable interface for viewing and managing data

**Tasks**:
1. Create main application shell
   - Initialize Textual app
   - Set up screen management
   - Implement navigation system (keyboard shortcuts)

2. Implement Epic UI
   - Epic list view with filtering (active, paused, completed)
   - Epic detail view showing title, description, status, goals
   - Epic creation/editing forms
   - Navigation to epic notes

3. Implement Task UI
   - Task list view with priority grouping
   - Task detail view
   - Task creation/editing forms
   - Quick status updates (keyboard shortcuts for todo→in_progress→done)

4. Dashboard screen
   - Summary of active epics
   - High priority tasks (P0, P1)
   - Upcoming calendar events
   - Current time manager session

**Deliverables**:
- Functional TUI for creating and managing epics and tasks
- Keyboard navigation working
- Can launch editor for notes from UI

### Phase 3: Calendar Integration
**Goal**: Import and display calendar events

**Tasks**:
1. Implement iCal sync
   - Parse iCal files (local file or URL)
   - Extract event details (title, start, end, location)
   - Store in calendar_events table
   - Handle recurring events

2. Calendar UI
   - Day/week view of events
   - Event detail view
   - Navigation to event notes
   - Visual indicators for upcoming events

3. Background sync
   - Periodic sync (configurable interval)
   - Conflict resolution for modified events
   - Notification of new/changed events

**Deliverables**:
- Calendar events visible in UI
- Notes can be attached to calendar events
- Dashboard shows upcoming meetings

### Phase 4: Time Manager
**Goal**: Intelligent task scheduling and pomodoro-style work sessions

**Tasks**:
1. Implement scheduling algorithm
   - Check for calendar events in next time window
   - Query P0 tasks
   - Get current epic's next item
   - Find most urgent P1 task
   - Return recommendation with reasoning

2. Session tracking
   - Start/stop timer for work sessions
   - Record session in database
   - Track completion status
   - Add session notes

3. Notifications
   - Desktop notifications when session ends
   - Reminder for breaks
   - Notification for upcoming meetings (5-10 min warning)

4. Time Manager UI
   - Current session display with countdown timer
   - "What should I work on now?" button
   - Session history view
   - Statistics (tasks completed, time spent by epic/priority)

**Deliverables**:
- Working time manager with priority logic
- Pomodoro-style sessions with notifications
- Session tracking and history

### Phase 5: Polish and Advanced Features
**Goal**: Enhance usability and add power features

**Tasks**:
1. Enhanced search
   - Full-text search across tasks, epics, notes
   - Filter combinations
   - Saved searches

2. Reporting and analytics
   - Time spent per epic
   - Task completion velocity
   - Calendar time analysis

3. Configuration system
   - Customizable session durations
   - Calendar sync settings
   - Notification preferences
   - iCal source configuration

4. Data export/import
   - Export to JSON/CSV
   - Backup functionality
   - Import from other systems

5. Keyboard shortcuts customization
   - Configurable keybindings
   - Vim-style navigation option

**Deliverables**:
- Polished, feature-complete application
- User documentation
- Configuration options

## Technical Requirements

### Python Version
- Minimum: Python 3.10
- Target: Python 3.12+

### Dependencies
- **textual**: TUI framework (>=0.50.0)
- **icalendar**: iCal parsing
- **python-dateutil**: Date/time utilities
- **click**: CLI argument parsing (for future CLI commands)
- **pytest**: Testing framework
- **pytest-asyncio**: Async test support
- **freezegun**: Time mocking for tests

### Configuration
Location: `~/.config/jas/config.toml`

```toml
[database]
path = "~/.local/share/jas/jas.db"

[notes]
directory = "~/jas-notes"
editor = "$EDITOR"  # Falls back to vim, nano, etc.

[calendar]
ical_sources = [
    "~/.local/share/calendars/personal.ics",
    # "https://calendar.example.com/user/feed.ics"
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

### Platform Support
- Primary: Linux
- Secondary: macOS
- Tertiary: Windows (via WSL or native terminal)

### Performance Considerations
- Database queries should be optimized with indexes
- Calendar sync should be async/non-blocking
- UI should remain responsive during operations
- Large note collections should paginate

## Open Questions / Design Decisions

1. **Epic "next item" tracking**: How to determine what's next for an epic?
   - Option A: Manual "current focus" field on epic
   - Option B: Linked task list with explicit ordering
   - Option C: AI/heuristic based on recent activity
   - **Recommendation**: Start with Option A (manual), add Option B in Phase 5

2. **Note format**: Plain text, Markdown, or both?
   - **Recommendation**: Markdown (allows rich formatting, still readable as plain text)

3. **Calendar event modification**: Should JAS support modifying calendar events?
   - **Recommendation**: No for Phase 3, read-only sync is sufficient

4. **Multi-calendar support**: Should we support multiple iCal sources?
   - **Recommendation**: Yes, store as list in config

5. **Task dependencies**: Should tasks be able to block other tasks?
   - **Recommendation**: Not in initial phases, add in Phase 5 if needed

6. **Time tracking**: Should we track actual time spent vs estimated?
   - **Recommendation**: Track actual time via sessions, add estimation in Phase 5

## Success Metrics

- Can manage 100+ tasks without performance degradation
- Can sync calendar with 1000+ events efficiently
- Time manager provides useful recommendations 90%+ of the time
- UI is responsive (<100ms for most operations)
- Database operations complete within 50ms for typical queries

## Risk Mitigation

1. **iCal parsing complexity**: Use well-tested icalendar library, start with simple cases
2. **SQLite locking issues**: Use WAL mode, implement retry logic with exponential backoff
3. **Cross-platform compatibility**: Test on Linux first, add CI for macOS
4. **Textual learning curve**: Start with simple layouts, reference documentation extensively
5. **Data loss**: Implement auto-backup before destructive operations

## Future Enhancements (Beyond MVP)

- Mobile companion app (read-only view)
- Web dashboard
- Integration with Git for code-related tasks
- AI-powered task prioritization
- Voice note capture
- Team collaboration features (though designed for single-user)
- Plugin system for custom integrations
