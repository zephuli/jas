"""Main entry point for JAS application."""

from pathlib import Path

import click

from jas.config import get_config


@click.group()
def main():
    """JAS - Personal time management and productivity tool."""
    # Ensure configuration is loaded
    get_config()


@main.command()
def run():
    """Launch the JAS TUI application."""
    from jas.ui.app import run_app

    run_app()


@main.command()
def init():
    """Initialize JAS database and directories."""
    from jas.database.schema import initialize_database
    from jas.notes.manager import NotesManager

    config = get_config()

    # Initialize database
    click.echo(f"Initializing database at {config.database_path}...")
    initialize_database()
    click.echo("✓ Database initialized successfully.")

    # Create notes directory structure
    click.echo(f"Creating notes directory at {config.notes_directory}...")
    notes_manager = NotesManager()
    notes_manager.initialize_directories()
    click.echo("✓ Notes directory created successfully.")

    click.echo("\n✓ JAS initialized! Run 'jas run' to start the application.")


@main.command()
@click.option("--days", default=7, help="Number of days to analyze")
def stats(days):
    """Show productivity statistics."""
    from jas.utils.analytics import Analytics

    analytics = Analytics()
    summary = analytics.get_productivity_summary(days)

    click.echo(f"\n=== Productivity Summary (Last {days} days) ===\n")
    click.echo(f"Tasks completed: {summary['tasks_completed']}")
    click.echo(f"Completion rate: {summary['completion_rate']:.1f}%")
    click.echo(f"Total work time: {summary['total_time_minutes']} minutes ({summary['total_time_minutes'] // 60}h {summary['total_time_minutes'] % 60}m)")
    click.echo(f"Total sessions: {summary['total_sessions']}")

    if summary['time_by_type']:
        click.echo("\nTime by type:")
        for session_type, stats in summary['time_by_type'].items():
            minutes = stats['total_minutes']
            click.echo(f"  {session_type}: {minutes} min ({minutes // 60}h {minutes % 60}m) - {stats['sessions']} sessions")


@main.command()
def epics():
    """List all active epics."""
    from jas.database.models import Epic

    active_epics = Epic.get_all(status="active")

    if not active_epics:
        click.echo("No active epics")
        return

    click.echo("\n=== Active Epics ===\n")
    for epic in active_epics:
        click.echo(f"[{epic.id}] {epic.title}")
        if epic.current_goal:
            click.echo(f"    Goal: {epic.current_goal}")
        click.echo()


@main.command()
@click.option("--priority", "-p", type=int, help="Filter by priority (0-3)")
@click.option("--status", "-s", help="Filter by status")
def tasks(priority, status):
    """List tasks."""
    from jas.database.models import Task

    if status:
        task_list = Task.get_all(status=status, priority=priority)
    elif priority is not None:
        task_list = Task.get_all(priority=priority)
    else:
        task_list = Task.get_all()

    if not task_list:
        click.echo("No tasks found")
        return

    click.echo("\n=== Tasks ===\n")
    for task in task_list:
        status_badge = f"[{task.status}]"
        click.echo(f"P{task.priority} {status_badge} [{task.id}] {task.title}")


@main.command()
@click.argument("query")
def search(query):
    """Search across epics, tasks, and notes."""
    from jas.utils.search import search_all

    results = search_all(query)

    if not results:
        click.echo("No results found")
        return

    click.echo(f"\n=== Search Results for '{query}' ===\n")
    for result in results:
        click.echo(f"[{result.entity_type}] {result.title}")
        if result.snippet:
            click.echo(f"  {result.snippet}")
        click.echo()


@main.command()
@click.option("--format", "-f", type=click.Choice(["json", "csv"]), default="json", help="Export format")
@click.option("--output", "-o", type=click.Path(), help="Output path")
def export(format, output):
    """Export data to JSON or CSV."""
    from datetime import datetime

    from jas.utils.export import export_to_csv, export_to_json

    if not output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if format == "json":
            output = f"jas_export_{timestamp}.json"
        else:
            output = f"jas_export_{timestamp}"

    output_path = Path(output)

    try:
        if format == "json":
            export_to_json(output_path)
            click.echo(f"✓ Data exported to {output_path}")
        else:
            export_to_csv(output_path)
            click.echo(f"✓ Data exported to {output_path}/")
    except Exception as e:
        click.echo(f"✗ Export failed: {e}", err=True)


@main.command()
def sync_calendar():
    """Sync calendar from iCal sources."""
    from jas.calendar.ical_sync import sync_all_sources

    config = get_config()
    sources = config.get("calendar.ical_sources", [])

    if not sources:
        click.echo("No calendar sources configured")
        click.echo("Add sources to ~/.config/jas/config.toml")
        return

    try:
        count = sync_all_sources(sources)
        click.echo(f"✓ Synced {count} events from {len(sources)} source(s)")
    except Exception as e:
        click.echo(f"✗ Sync failed: {e}", err=True)


@main.command()
def recommend():
    """Get work recommendation."""
    from jas.time_manager.scheduler import Scheduler

    scheduler = Scheduler()
    rec = scheduler.get_recommendation()

    click.echo("\n=== Recommendation ===\n")
    click.echo(f"Title: {rec.title}")
    click.echo(f"Type: {rec.session_type}")
    click.echo(f"Reason: {rec.priority_reason}")
    click.echo(f"Duration: {rec.duration_minutes} minutes")
    click.echo(f"\n{rec.description}\n")


@main.command()
@click.option("--create-example", is_flag=True, help="Create example config file")
def config(create_example):
    """Show configuration or create example config."""
    config_obj = get_config()

    if create_example:
        config_path = Path.home() / ".config" / "jas" / "config.toml"
        config_path.parent.mkdir(parents=True, exist_ok=True)

        example_config = """# JAS Configuration

[database]
path = "~/.local/share/jas/jas.db"

[notes]
directory = "~/jas-notes"
editor = "$EDITOR"  # Falls back to vim, nano, etc.

[calendar]
# Add your iCal file paths or URLs
ical_sources = [
    # "~/.local/share/calendars/personal.ics",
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
"""

        with open(config_path, "w") as f:
            f.write(example_config)

        click.echo(f"✓ Example config created at {config_path}")
        click.echo("Edit this file to customize your settings.")
    else:
        click.echo(f"Config file: {config_obj.config_path}")
        click.echo(f"Database: {config_obj.database_path}")
        click.echo(f"Notes directory: {config_obj.notes_directory}")


@main.command()
def version():
    """Show version information."""
    click.echo("JAS v0.1.0")
    click.echo("Personal Productivity System")


if __name__ == "__main__":
    main()
