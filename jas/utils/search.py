"""Search functionality."""

from jas.database.connection import get_db
from jas.database.models import Epic, Note, Task


class SearchResult:
    """Search result container."""

    def __init__(self, entity_type: str, entity_id: int, title: str, snippet: str):
        """Initialize search result."""
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.title = title
        self.snippet = snippet


def search_all(query: str, limit: int = 50) -> list[SearchResult]:
    """Search across all entities.

    Args:
        query: Search query
        limit: Maximum results

    Returns:
        List of search results
    """
    results = []
    query_lower = query.lower()

    # Search epics
    epics = Epic.get_all()
    for epic in epics:
        if query_lower in epic.title.lower():
            results.append(
                SearchResult(
                    entity_type="epic",
                    entity_id=epic.id,
                    title=epic.title,
                    snippet=epic.description[:100] if epic.description else "",
                )
            )
        elif epic.description and query_lower in epic.description.lower():
            results.append(
                SearchResult(
                    entity_type="epic",
                    entity_id=epic.id,
                    title=epic.title,
                    snippet=epic.description[:100],
                )
            )

    # Search tasks
    tasks = Task.get_all()
    for task in tasks:
        if query_lower in task.title.lower():
            results.append(
                SearchResult(
                    entity_type="task",
                    entity_id=task.id,
                    title=task.title,
                    snippet=f"P{task.priority} - {task.status}",
                )
            )
        elif task.description and query_lower in task.description.lower():
            results.append(
                SearchResult(
                    entity_type="task",
                    entity_id=task.id,
                    title=task.title,
                    snippet=task.description[:100],
                )
            )

    # Search notes (metadata only, not file contents)
    db = get_db()
    rows = db.fetch_all("SELECT * FROM notes")
    for row in rows:
        note = Note.from_row(row)
        if query_lower in note.title.lower():
            results.append(
                SearchResult(
                    entity_type="note",
                    entity_id=note.id,
                    title=note.title,
                    snippet=f"{note.entity_type or 'standalone'} note",
                )
            )

    return results[:limit]


def search_epics(query: str) -> list[Epic]:
    """Search epics by title or description.

    Args:
        query: Search query

    Returns:
        List of matching epics
    """
    query_lower = query.lower()
    epics = Epic.get_all()

    results = []
    for epic in epics:
        if query_lower in epic.title.lower():
            results.append(epic)
        elif epic.description and query_lower in epic.description.lower():
            results.append(epic)

    return results


def search_tasks(query: str) -> list[Task]:
    """Search tasks by title or description.

    Args:
        query: Search query

    Returns:
        List of matching tasks
    """
    query_lower = query.lower()
    tasks = Task.get_all()

    results = []
    for task in tasks:
        if query_lower in task.title.lower():
            results.append(task)
        elif task.description and query_lower in task.description.lower():
            results.append(task)

    return results
