from app.schemas import TaskCreate, TaskResponse


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, TaskResponse] = {}
        self._next_id = 1

    def reset(self) -> None:
        self._tasks.clear()
        self._next_id = 1

    def create(self, payload: TaskCreate, owner_id: int) -> TaskResponse:
        task = TaskResponse(
            id=self._next_id,
            title=payload.title,
            description=payload.description,
            status=payload.status,
            priority=payload.priority,
            owner_id=owner_id,
        )
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def list_for_user(
        self,
        owner_id: int,
        status: str | None = None,
        min_priority: int | None = None,
    ) -> list[TaskResponse]:
        tasks = [t for t in self._tasks.values() if t.owner_id == owner_id]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        if min_priority is not None:
            tasks = [t for t in tasks if t.priority >= min_priority]
        return sorted(tasks, key=lambda t: t.id)

    def get(self, task_id: int) -> TaskResponse | None:
        return self._tasks.get(task_id)

    def update_status(self, task_id: int, status: str) -> TaskResponse | None:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        updated = task.model_copy(update={"status": status})
        self._tasks[task_id] = updated
        return updated

    def delete(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True

    def all_tasks(self) -> list[TaskResponse]:
        return list(self._tasks.values())

    def stats(self) -> dict[str, int]:
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self._tasks.values():
            by_status[task.status] += 1
        return by_status


storage = TaskStorage()
