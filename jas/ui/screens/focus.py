"""Focus Mode - Single task view for deep work."""

from datetime import datetime

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Center, Container, Horizontal, Middle, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static

from jas.calendar.event_manager import EventManager
from jas.database.models import Epic, Task
from jas.time_manager.scheduler import Scheduler


class FocusScreen(Screen):
    """Focus mode - shows ONE thing to work on right now."""

    CSS = """
    .focus-container {
        width: 100%;
        height: 100%;
        padding: 1;
    }

    .overview-bar {
        height: 5;
        padding: 1;
        margin: 0 0 1 0;
        background: $panel-darken-1;
    }

    .overview-section {
        width: 1fr;
        padding: 0 1;
        height: 100%;
    }

    .overview-title {
        text-style: bold;
        color: $text-muted;
        height: 1;
    }

    .overview-item {
        color: $text;
        height: auto;
    }

    .detail-panel {
        border: heavy $primary;
        padding: 1 2;
        margin: 0 0 1 0;
        background: $panel;
        height: 1fr;
        min-height: 8;
        overflow: hidden;
    }

    .detail-header {
        text-style: bold;
        color: $accent;
        padding: 0 0 1 0;
        border-bottom: solid $primary;
        margin: 0 0 1 0;
    }

    .detail-row {
        height: auto;
        padding: 0;
        margin: 0;
    }

    .detail-label {
        width: 15;
        color: $text-muted;
        text-style: bold;
    }

    .detail-value {
        width: 1fr;
        color: $text;
    }

    .description-section {
        margin: 1 0;
    }

    .description-label {
        color: $text-muted;
        text-style: bold;
        padding: 0 0 0 0;
    }

    .description-content {
        border: solid $primary-darken-1;
        padding: 1;
        margin: 0;
        background: $surface;
        min-height: 3;
        max-height: 6;
        overflow: hidden;
    }

    .action-buttons {
        align: center middle;
        height: auto;
        padding: 0;
        margin: 0 0 1 0;
    }

    .nav-hint {
        text-align: center;
        color: $text-muted;
        padding: 0;
    }

    .counter {
        text-align: right;
        color: $text-muted;
        padding: 0 0 1 0;
    }
    """

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("d", "mark_done", "Done", key_display="d"),
        Binding("g", "complete_goal", "Complete Goal", key_display="g"),
        Binding("n", "next_recommendation", "Next", key_display="n"),
        Binding("p", "prev_recommendation", "Prev", key_display="p"),
        Binding("o", "open_detail", "Open Detail", key_display="o"),
    ]

    def __init__(self):
        """Initialize focus screen."""
        super().__init__()
        self.scheduler = Scheduler()
        self.current_recommendation = None
        self.all_recommendations = []
        self.recommendation_index = 0

    def compose(self) -> ComposeResult:
        """Compose the focus UI."""
        with Vertical(classes="focus-container"):
            # Overview bar at top
            with Horizontal(classes="overview-bar"):
                with Vertical(classes="overview-section"):
                    yield Static("Active Epics", classes="overview-title")
                    yield Static("", id="overview-epics", classes="overview-item")

                with Vertical(classes="overview-section"):
                    yield Static("Priority Tasks", classes="overview-title")
                    yield Static("", id="overview-tasks", classes="overview-item")

                with Vertical(classes="overview-section"):
                    yield Static("Next Event", classes="overview-title")
                    yield Static("", id="overview-event", classes="overview-item")

            # Item counter
            yield Static("", id="item-counter", classes="counter")

            # Detail panel
            with Container(classes="detail-panel fill"):
                yield Static("", id="detail-header", classes="detail-header")

                # Fields will be dynamically added based on entity type
                yield Static("", id="detail-fields")

                # Description section
                with Vertical(classes="description-section"):
                    yield Static("Description:", classes="description-label")
                    yield Static("", id="description-content", classes="description-content")

            # Action buttons
            with Horizontal(classes="action-buttons"):
                yield Button("Mark Done", id="done-btn", variant="primary")
                yield Button("Next", id="next-btn")
                yield Button("Complete Goal", id="goal-btn", variant="warning")

            yield Static("D: Done | G: Complete Goal | N: Next | P: Prev | Esc: Back", classes="nav-hint")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.get_recommendation()
        self.update_overview()
        self.set_interval(30.0, self.update_overview)

    def get_recommendation(self) -> None:
        """Get and display the current recommendation."""
        self.all_recommendations = self.scheduler.get_all_recommendations()
        self.recommendation_index = 0
        self.current_recommendation = self.all_recommendations[0] if self.all_recommendations else None
        self.update_display()

    def update_display(self) -> None:
        """Update the focus display."""
        if not self.current_recommendation:
            self.show_no_work()
            return

        rec = self.current_recommendation

        # Update counter
        counter_widget = self.query_one("#item-counter", Static)
        total = len(self.all_recommendations)
        current = self.recommendation_index + 1
        counter_widget.update(f"Item {current} of {total}")

        # Build detail fields based on entity type
        fields_html = ""

        if rec.session_type == "task" and rec.entity_id:
            try:
                task_id = int(rec.entity_id)
                task = Task.get_by_id(task_id)
                if task:
                    # Header
                    header_widget = self.query_one("#detail-header", Static)
                    header_widget.update(f"TASK: {task.title}")

                    # Fields
                    priority_colors = {0: "red", 1: "yellow", 2: "cyan", 3: "white"}
                    priority_color = priority_colors.get(task.priority, "white")
                    priority_text = f"[{priority_color}]P{task.priority}[/{priority_color}]"

                    fields_html = f"""ID:           {task.id}
Type:         Task
Priority:     {priority_text}
Status:       {task.status.upper()}"""

                    # Add epic if associated
                    if task.epic_id:
                        epic = Epic.get_by_id(task.epic_id)
                        if epic:
                            fields_html += f"\nEpic:         {epic.title}"

                    # Add timestamps
                    if task.created_at:
                        created = task.created_at.strftime("%Y-%m-%d %H:%M")
                        fields_html += f"\nCreated:      {created}"

                    if task.completed_at:
                        completed = task.completed_at.strftime("%Y-%m-%d %H:%M")
                        fields_html += f"\nCompleted:    {completed}"

                    # Description
                    desc_widget = self.query_one("#description-content", Static)
                    desc_widget.update(task.description or "No description")
            except (ValueError, TypeError):
                pass

        elif rec.session_type == "epic" and rec.entity_id:
            try:
                epic_id = int(rec.entity_id)
                epic = Epic.get_by_id(epic_id)
                if epic:
                    # Header
                    header_widget = self.query_one("#detail-header", Static)
                    header_widget.update(f"EPIC: {epic.title}")

                    # Fields
                    fields_html = f"""ID:           {epic.id}
Type:         Epic
Status:       {epic.status.upper()}"""

                    if epic.current_goal:
                        fields_html += f"\nGoal:         {epic.current_goal}"

                    # Add timestamps
                    if epic.created_at:
                        created = epic.created_at.strftime("%Y-%m-%d %H:%M")
                        fields_html += f"\nCreated:      {created}"

                    # Description
                    desc_widget = self.query_one("#description-content", Static)
                    desc_widget.update(epic.description or "No description")
            except (ValueError, TypeError):
                pass

        elif rec.session_type == "meeting":
            # Header
            header_widget = self.query_one("#detail-header", Static)
            header_widget.update(f"MEETING: {rec.title}")

            # Fields
            fields_html = f"""Type:         Calendar Event
Duration:     {rec.duration_minutes} minutes"""

            # Description
            desc_widget = self.query_one("#description-content", Static)
            desc_widget.update(rec.description)

        elif rec.session_type == "break":
            # Header
            header_widget = self.query_one("#detail-header", Static)
            header_widget.update("BREAK")

            # Fields
            fields_html = "Type:         Break"

            # Description
            desc_widget = self.query_one("#description-content", Static)
            desc_widget.update(rec.description)

        # Update fields
        fields_widget = self.query_one("#detail-fields", Static)
        fields_widget.update(fields_html)

        # Update button states (keep layout stable by disabling instead of hiding)
        done_btn = self.query_one("#done-btn", Button)
        goal_btn = self.query_one("#goal-btn", Button)

        done_btn.display = True
        goal_btn.display = True

        if rec.session_type == "epic":
            done_btn.disabled = True
            goal_btn.disabled = False
        else:
            done_btn.disabled = False
            goal_btn.disabled = True

    def update_overview(self) -> None:
        """Update the overview section at the top."""
        # Update epics overview - compact
        epics_widget = self.query_one("#overview-epics", Static)
        active_epics = Epic.get_all(status="active")
        if active_epics:
            count = len(active_epics)
            first_epic = active_epics[0].title[:20] + "..." if len(active_epics[0].title) > 20 else active_epics[0].title
            epics_widget.update(f"{count} active\n{first_epic}")
        else:
            epics_widget.update("None")

        # Update tasks overview - compact
        tasks_widget = self.query_one("#overview-tasks", Static)
        p0_tasks = Task.get_all(priority=0, status="todo")
        p0_in_progress = Task.get_all(priority=0, status="in_progress")
        all_p0 = p0_tasks + p0_in_progress

        if all_p0:
            count = len(all_p0)
            first_task = all_p0[0].title[:20] + "..." if len(all_p0[0].title) > 20 else all_p0[0].title
            tasks_widget.update(f"{count} P0 tasks\n{first_task}")
        else:
            # Check for P1
            p1_tasks = Task.get_all(priority=1, status="todo")[:1]
            if p1_tasks:
                title = p1_tasks[0].title[:20] + "..." if len(p1_tasks[0].title) > 20 else p1_tasks[0].title
                tasks_widget.update(f"P1: {title}")
            else:
                tasks_widget.update("All clear!")

        # Update next event - compact
        event_widget = self.query_one("#overview-event", Static)
        event_manager = EventManager()
        next_event = event_manager.get_next_event()

        if next_event:
            now = datetime.now()
            time_until = next_event.start_time - now
            hours_until = time_until.total_seconds() / 3600

            if hours_until < 1:
                mins = int(time_until.total_seconds() / 60)
                time_str = f"in {mins}m"
            elif hours_until < 24:
                time_str = f"in {int(hours_until)}h"
            else:
                time_str = next_event.start_time.strftime("%m/%d %H:%M")

            title = next_event.title[:20] + "..." if len(next_event.title) > 20 else next_event.title
            event_widget.update(f"{time_str}\n{title}")
        else:
            event_widget.update("None today")

    def show_no_work(self) -> None:
        """Show message when no work is available."""
        header_widget = self.query_one("#detail-header", Static)
        header_widget.update("ALL CAUGHT UP")

        fields_widget = self.query_one("#detail-fields", Static)
        fields_widget.update("Type:         Break")

        desc_widget = self.query_one("#description-content", Static)
        desc_widget.update("No urgent tasks right now.\nTake a break or plan ahead.")

        meta_widget = self.query_one("#meta-info", Static)
        meta_widget.update("Press 'n' to see other tasks")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "done-btn":
            self.action_mark_done()
        elif event.button.id == "goal-btn":
            self.action_complete_goal()
        elif event.button.id == "next-btn":
            self.action_next_recommendation()

    def action_mark_done(self) -> None:
        """Mark the current item as done."""
        if not self.current_recommendation:
            return

        rec = self.current_recommendation

        if rec.session_type == "task" and rec.entity_id:
            try:
                task_id = int(rec.entity_id)
                task = Task.get_by_id(task_id)
                if task:
                    task.status = "done"
                    task.completed_at = datetime.now()
                    task.save()
                    self.notify(f"Task completed: {task.title}")

                    # Get next recommendation
                    self.get_recommendation()
                    self.update_overview()
            except (ValueError, TypeError):
                self.notify("Could not mark task as done", severity="error")

    def action_next_recommendation(self) -> None:
        """Get next recommendation (skip current)."""
        if not self.all_recommendations:
            self.get_recommendation()
            return

        self.recommendation_index = (self.recommendation_index + 1) % len(self.all_recommendations)
        self.current_recommendation = self.all_recommendations[self.recommendation_index]
        self.update_display()

        total = len(self.all_recommendations)
        current = self.recommendation_index + 1
        self.notify(f"Showing {current} of {total}")

    def action_prev_recommendation(self) -> None:
        """Go to previous recommendation."""
        if not self.all_recommendations:
            self.get_recommendation()
            return

        self.recommendation_index = (self.recommendation_index - 1) % len(self.all_recommendations)
        self.current_recommendation = self.all_recommendations[self.recommendation_index]
        self.update_display()

        total = len(self.all_recommendations)
        current = self.recommendation_index + 1
        self.notify(f"Showing {current} of {total}")

    def action_open_detail(self) -> None:
        """Open the current item in its detail screen if available."""
        if not self.current_recommendation:
            self.notify("No item to open", severity="warning")
            return

        rec = self.current_recommendation

        if rec.session_type == "task" and rec.entity_id:
            try:
                from jas.ui.screens.tasks import TaskDetailScreen

                task_id = int(rec.entity_id)
                self.app.push_screen(TaskDetailScreen(task_id))
            except (ValueError, TypeError):
                self.notify("Could not open task", severity="error")
        elif rec.session_type == "epic" and rec.entity_id:
            try:
                from jas.ui.screens.epics import EpicDetailScreen

                epic_id = int(rec.entity_id)
                self.app.push_screen(EpicDetailScreen(epic_id))
            except (ValueError, TypeError):
                self.notify("Could not open epic", severity="error")
        else:
            self.notify("No detail view for this item", severity="warning")

    def action_complete_goal(self) -> None:
        """Complete current epic goal and set new one."""
        if not self.current_recommendation:
            return

        rec = self.current_recommendation

        if rec.session_type == "epic" and rec.entity_id:
            try:
                epic_id = int(rec.entity_id)
                epic = Epic.get_by_id(epic_id)
                if epic and epic.current_goal:
                    # Save current goal to history
                    from jas.database.connection import get_db
                    db = get_db()
                    db.execute(
                        "INSERT INTO epic_goals (epic_id, goal_text, achieved_at) VALUES (?, ?, ?)",
                        (epic_id, epic.current_goal, datetime.now().isoformat())
                    )

                    # Show input screen for new goal
                    self.app.push_screen(NewGoalScreen(epic), self.on_new_goal_set)
                else:
                    self.notify("No current goal to complete", severity="warning")
            except (ValueError, TypeError) as e:
                self.notify(f"Could not complete goal: {e}", severity="error")

    def on_new_goal_set(self, new_goal: str | None) -> None:
        """Handle new goal being set."""
        if new_goal:
            self.notify(f"New goal set!")
            # Refresh
            self.get_recommendation()
            self.update_overview()
        else:
            self.notify("Goal update cancelled")


class NewGoalScreen(Screen):
    """Screen for entering a new epic goal."""

    CSS = """
    NewGoalScreen {
        align: center middle;
    }

    .goal-container {
        width: 60;
        border: heavy $primary;
        padding: 3;
        background: $panel;
    }

    .goal-title {
        text-align: center;
        text-style: bold;
        color: $accent;
        padding: 1 0 2 0;
    }

    .goal-epic-name {
        text-align: center;
        color: $text-muted;
        padding: 0 0 2 0;
    }

    .goal-old {
        padding: 1 0 2 0;
        color: $success;
    }

    .goal-input-label {
        padding: 1 0;
    }
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("ctrl+s", "save", "Save"),
    ]

    def __init__(self, epic: Epic):
        """Initialize with epic."""
        super().__init__()
        self.epic = epic

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Container(classes="goal-container"):
            yield Static("Complete Goal & Set New One", classes="goal-title")
            yield Static(f"Epic: {self.epic.title}", classes="goal-epic-name")

            if self.epic.current_goal:
                yield Static(
                    f"Completed: {self.epic.current_goal}",
                    classes="goal-old"
                )

            yield Label("New Goal:", classes="goal-input-label")
            yield Input(
                placeholder="What's the next goal for this epic?",
                id="goal-input"
            )

            with Horizontal(classes="action-buttons"):
                yield Button("Save Goal", id="save-btn", variant="success")
                yield Button("Cancel", id="cancel-btn")

    def on_mount(self) -> None:
        """Focus the input on mount."""
        self.query_one("#goal-input", Input).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "save-btn":
            self.action_save()
        elif event.button.id == "cancel-btn":
            self.action_cancel()

    def action_save(self) -> None:
        """Save the new goal."""
        goal_input = self.query_one("#goal-input", Input)
        new_goal = goal_input.value.strip()

        if not new_goal:
            self.notify("Goal cannot be empty", severity="error")
            return

        # Update epic
        self.epic.current_goal = new_goal
        self.epic.save()

        # Return the new goal
        self.dismiss(new_goal)

    def action_cancel(self) -> None:
        """Cancel goal setting."""
        self.dismiss(None)
