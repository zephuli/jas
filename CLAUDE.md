# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JAS is a personal time management, task management, and work tool built with Python and Textual TUI framework. It's designed for single-user operation.

## Core Architecture

### Technology Stack
- **Language**: Python
- **UI Framework**: Textual (https://textual.textualize.io) - TUI framework
- **Database**: SQLite (single-user, simple locking model for concurrent access is acceptable)

### Data Model

The system has four main entities:

1. **Epics**: Long-running projects (potentially multi-year)
   - Fields: Title, Description, Status
   - Associated: Notes, Current Goal, Past Goals

2. **Tasks**: Simple task management
   - Fields: Priority (P0, P1, etc.), Title, Description, Status

3. **Notes**: File-based storage in directory structure
   - Can be associated with Epics, Tasks, and Calendar events
   - Each entity should have UI navigation to view/add notes

4. **Calendar Integration**: iCal integration for calendar events

### Time Manager Feature

The Time Manager is the core scheduling feature that provides 30-minute work blocks (pomodoro-style). Priority order:
1. Meetings from calendar
2. P0 tasks
3. Next item for current epic
4. Most urgent P1 task

Should provide task recommendations and send notifications when time blocks complete.

## Project Structure

When developing, organize code to separate:
- Database models and schema (SQLite)
- Textual UI components and screens
- Calendar integration logic (iCal)
- File-based notes management
- Time Manager scheduling logic

## UI Development Guidelines

**IMPORTANT**: Before making ANY changes to the UI, especially Focus Mode, you MUST:
1. Read `REQUIREMENTS.md` section "UI Requirements"
2. Understand that Focus Mode requires BOTH the overview bar AND the detail panel
3. Never remove components without explicit user approval
4. Follow the "NO EMOJIS" and "taskwarrior-tui style" guidelines strictly

The Focus Mode UI requirements are documented in detail in REQUIREMENTS.md. These are hard requirements that must not be violated.

## Development Commands

- Run in nix-shell: `nix-shell --run "python3 -m jas run"`
- All Python dependencies are provided via shell.nix
