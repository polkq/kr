from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskResponse, TaskStatusUpdate, UserResponse
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: UserResponse = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> TaskResponse:
    return store.create(payload, current_user.id)


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    status: str | None = Query(default=None),
    min_priority: int | None = Query(default=None),
    current_user: UserResponse = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> list[TaskResponse]:
    return store.list_for_user(current_user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    current_user: UserResponse = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> TaskResponse:
    task = store.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: UserResponse = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> TaskResponse:
    task = store.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    updated = store.update_status(task_id, payload.status)
    assert updated is not None
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: UserResponse = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> Response:
    task = store.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    store.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
