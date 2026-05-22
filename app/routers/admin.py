from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStatsResponse, UserResponse
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsResponse)
def get_stats(
    _: UserResponse = Depends(require_admin),
    store: TaskStorage = Depends(get_storage),
) -> AdminStatsResponse:
    by_status = store.stats()
    return AdminStatsResponse(
        total_tasks=sum(by_status.values()),
        by_status=by_status,
    )


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_task(
    task_id: int,
    _: UserResponse = Depends(require_admin),
    store: TaskStorage = Depends(get_storage),
) -> Response:
    if not store.delete(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
