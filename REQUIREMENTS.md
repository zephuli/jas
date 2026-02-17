# Overview

JAS is my hack for time management, task management, and general work tool.

# Architecture
JAS is backed by a sqlite database.  Since this is only designed to be used by one person, we don't need to worry about concurrency too much, and its fine if commands that are run concurrently wait for the DB to be unlocked to continue.

JAS should use Python as its main programming language, and Textual (https://textual.textualize.io) as the TUI framework to base the UI off of. 

# Features

## Notes System
Notes are stored on disk in a directory structure, and can be associated with Epics, Tasks, and Calendar invites.  There should be a place in the UI for each epic/task/meeting to be able to navigate to notes, and add them if needed.

## Epic System
Epics are long running, sometimes multi year projects.  Each epic will have Title, Description, Status fields.  Epics will have way to easily store notes about the epic, as well as Current Goal, past Goals, etc.

## Task System
The task system should be a simple one, with Priority, Title, Description, Status fields.

## Calendar Integration
JAS should integrate with my iCal, so that it can help me manage my time by providing features around my calendar.

## Time Manager
The Time Manager feature will look at my current tasks, current epics, and calendar and give me a task to work on for the next 30 minutes.  Conceptually this should work similar to pomodoro, where it provides me a task, and can send me a notification when that task completes.

The priority order should go something like
- Meetings in my calendar
- P0 tasks outstanding
- Next thing for the current epic
- Next most urgent P1 task

# UI Requirements

## Focus Mode (Primary Interface)

Focus Mode is the default entry point for JAS and the primary working interface. It MUST include ALL of the following components:

### 1. Overview Bar (Top Banner) - REQUIRED
- **Location**: Top of screen, always visible
- **Height**: 5 lines maximum (compact)
- **Sections**: 3 columns, equal width
  - **Active Epics**: Shows count of active epics + first epic title (truncated to 20 chars)
  - **Priority Tasks**: Shows count of P0 tasks + first task title, OR first P1 task if no P0s, OR "All clear!"
  - **Next Event**: Shows time until next calendar event + event title (truncated to 20 chars)
- **Purpose**: Provides contextual awareness of overall workload at a glance
- **Styling**: Muted background (panel-darken-1), compact text

### 2. Item Counter - REQUIRED
- **Location**: Below overview bar, right-aligned
- **Format**: "Item X of Y"
- **Purpose**: Shows current position in work queue

### 3. Detail Panel - REQUIRED (taskwarrior-tui style)
- **Layout**: Structured field-based view (NOT centered text)
- **Header**: Bold header showing entity type and title (e.g., "TASK: Fix auth bug")
- **Fields**: Left-aligned labels with values, including:
  - For Tasks: ID, Type, Priority (color-coded: P0=red, P1=yellow, P2=cyan, P3=white), Status, Epic (if associated), Created timestamp, Completed timestamp
  - For Epics: ID, Type, Status, Goal, Created timestamp
  - For Meetings: Type, Duration
  - For Breaks: Type
- **Description Section**: Labeled "Description:" with bordered box containing full description text
- **Styling**: Heavy border, structured layout, information-dense

### 4. Action Buttons - REQUIRED
- **Buttons**:
  - "Mark Done" (visible for tasks only)
  - "Next" (cycle to next item)
  - "Complete Goal" (visible for epics only)
- **Layout**: Horizontal, centered

### 5. Keyboard Shortcuts Hint - REQUIRED
- **Location**: Bottom of screen
- **Text**: "D: Done | G: Complete Goal | N: Next | P: Prev | Esc: Back"

## Focus Mode Behavior Requirements

### Navigation Through Work Queue
- Focus Mode MUST cycle through ALL tasks (P0, P1, P2, P3), not just top priority
- "Next" (N key) and "Prev" (P key) navigate through full work queue
- Queue includes: Meetings → All P0 tasks → All Epics → All P1 tasks → All P2 tasks → All P3 tasks → Break
- After marking task done, automatically refresh queue and show next item

### Visual Style Requirements
- **NO EMOJIS** - Use text only, no emoji characters anywhere in the UI
- **NO CENTERED LAYOUTS** - Use structured, left-aligned field layouts like taskwarrior-tui
- **NO TIMER/SESSION UI** - No timer displays, progress bars, or session tracking in Focus Mode
- **COMPACT SPACING** - Minimize padding, maximize information density
- **PROFESSIONAL APPEARANCE** - Clean, minimal, keyboard-driven interface

### Information Display
- Show FULL entity details from database, not just recommendation summaries
- Display all relevant metadata (timestamps, associations, etc.)
- Description must show complete text, not truncated
- Priority must be color-coded for visual scanning
- Status must be displayed in uppercase for clarity

## Critical: Component Combination
The Focus Mode MUST include BOTH:
1. The overview bar (contextual awareness)
2. AND the detail panel (focused work)

Do NOT remove one in favor of the other. Both serve different purposes and are required.
