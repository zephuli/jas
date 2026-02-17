#!/usr/bin/env python3
"""Create demo data for JAS."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from jas.database.models import Epic, Task, TimeSession
from jas.database.schema import initialize_database
from jas.notes.manager import NotesManager


def create_demo_data():
    """Create demonstration data."""
    print("Creating demo data for JAS...\n")

    # Ensure database is initialized
    initialize_database()

    # Create epics
    print("Creating epics...")

    epic1 = Epic(
        title="Build Personal Website",
        description="Create a modern personal website with blog and portfolio",
        status="active",
        current_goal="Complete homepage design and implement responsive layout",
    )
    epic1.save()
    print(f"  ✓ Epic: {epic1.title}")

    epic2 = Epic(
        title="Learn Rust Programming",
        description="Master Rust for systems programming and WebAssembly",
        status="active",
        current_goal="Complete chapters 1-5 of The Rust Book",
    )
    epic2.save()
    print(f"  ✓ Epic: {epic2.title}")

    epic3 = Epic(
        title="Home Automation Project",
        description="Set up smart home automation with Home Assistant",
        status="paused",
        current_goal="Install and configure Home Assistant on Raspberry Pi",
    )
    epic3.save()
    print(f"  ✓ Epic: {epic3.title}")

    # Create tasks
    print("\nCreating tasks...")

    tasks_data = [
        # P0 - Critical
        ("Fix production bug in auth system", "Critical bug causing login failures", 0, "todo", epic1.id),
        ("Deploy security patch", "CVE-2024-1234 needs immediate patching", 0, "in_progress", None),

        # P1 - High priority
        ("Design homepage layout", "Create wireframes and mockups", 1, "todo", epic1.id),
        ("Set up CI/CD pipeline", "Configure GitHub Actions for auto-deploy", 1, "todo", epic1.id),
        ("Read Rust chapter 3", "Ownership and borrowing concepts", 1, "in_progress", epic2.id),
        ("Complete Rust exercises", "Rustlings exercises 1-20", 1, "todo", epic2.id),

        # P2 - Medium
        ("Write blog post about TDD", "Share learnings about test-driven development", 2, "todo", epic1.id),
        ("Research CSS frameworks", "Compare Tailwind vs Bootstrap", 2, "todo", epic1.id),
        ("Buy Raspberry Pi 5", "For home automation project", 2, "todo", epic3.id),

        # P3 - Low
        ("Organize bookmarks", "Clean up browser bookmarks folder", 3, "todo", None),
        ("Learn about WebGPU", "Research for future projects", 3, "todo", None),
    ]

    for title, desc, priority, status, epic_id in tasks_data:
        task = Task(
            title=title,
            description=desc,
            priority=priority,
            status=status,
            epic_id=epic_id,
        )
        task.save()
        print(f"  ✓ P{priority} Task: {title}")

    # Create some completed tasks
    print("\nCreating completed tasks...")

    completed_tasks = [
        ("Set up development environment", "Install Node.js, VS Code, Git", 1, epic1.id),
        ("Read Rust chapters 1-2", "Getting started with Rust", 1, epic2.id),
        ("Research web frameworks", "Compare Next.js, Astro, SvelteKit", 2, epic1.id),
    ]

    for title, desc, priority, epic_id in completed_tasks:
        task = Task(
            title=title,
            description=desc,
            priority=priority,
            status="done",
            epic_id=epic_id,
            completed_at=datetime.now() - timedelta(days=priority),
        )
        task.save()
        print(f"  ✓ Completed: {title}")

    # Create time sessions
    print("\nCreating time sessions...")

    now = datetime.now()

    sessions_data = [
        ("task", str(tasks_data[0][0]), now - timedelta(hours=2), 30, True),
        ("epic", str(epic1.id), now - timedelta(hours=4), 30, True),
        ("task", str(tasks_data[4][0]), now - timedelta(days=1), 30, True),
        ("break", None, now - timedelta(days=1, hours=3), 15, True),
    ]

    for session_type, entity_id, start_time, duration, completed in sessions_data:
        session = TimeSession(
            session_type=session_type,
            entity_id=entity_id,
            start_time=start_time,
            duration_minutes=duration,
            completed=completed,
            notes=f"Productive {session_type} session" if completed else None,
        )
        if completed:
            session.end_time = start_time + timedelta(minutes=duration)
        session.save()
        print(f"  ✓ Session: {session_type} ({duration} min)")

    # Create some notes
    print("\nCreating notes...")

    notes_manager = NotesManager()
    notes_manager.initialize_directories()

    note1 = notes_manager.create_note(
        title="Homepage Design Ideas",
        entity_type="epic",
        entity_id=str(epic1.id),
        content="""# Homepage Design Ideas

## Color Scheme
- Primary: #2563eb (blue)
- Secondary: #7c3aed (purple)
- Accent: #f59e0b (amber)

## Sections
1. Hero - Name, title, CTA
2. About - Brief bio
3. Projects - Portfolio showcase
4. Blog - Recent posts
5. Contact - Social links

## Inspiration
- https://example.com/portfolio1
- https://example.com/portfolio2
""",
    )
    print(f"  ✓ Note: {note1.title}")

    note2 = notes_manager.create_note(
        title="Rust Ownership Notes",
        entity_type="epic",
        entity_id=str(epic2.id),
        content="""# Rust Ownership Notes

## Key Concepts

### Ownership Rules
1. Each value has a single owner
2. When owner goes out of scope, value is dropped
3. Assignment transfers ownership (move)

### Borrowing
- `&T` - immutable reference
- `&mut T` - mutable reference
- Only one mutable reference OR multiple immutable references

## Examples
```rust
let s1 = String::from("hello");
let s2 = s1; // s1 is moved, no longer valid

let s3 = String::from("world");
let s4 = &s3; // s3 is borrowed, still valid
```
""",
    )
    print(f"  ✓ Note: {note2.title}")

    note3 = notes_manager.create_note(
        title="Project Ideas",
        content="""# Future Project Ideas

## Web Development
- [ ] Personal blog with MDX support
- [ ] Portfolio with 3D animations
- [ ] RSS reader app

## Systems Programming
- [ ] CLI tool in Rust
- [ ] Game engine basics
- [ ] WebAssembly experiments

## IoT
- [ ] Smart lighting control
- [ ] Temperature monitoring
- [ ] Automated plant watering
""",
    )
    print(f"  ✓ Note: {note3.title}")

    print("\n" + "=" * 60)
    print("✓ Demo data created successfully!")
    print("=" * 60)
    print("\nRun 'python3 -m jas run' to see the data in the TUI")
    print("\nTry these commands:")
    print("  python3 -m jas epics")
    print("  python3 -m jas tasks -p 0")
    print("  python3 -m jas stats")
    print("  python3 -m jas recommend")


if __name__ == "__main__":
    create_demo_data()
