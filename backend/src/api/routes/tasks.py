"""
Task API routes for CRUD operations.

This module implements RESTful endpoints for task management with:
- JWT authentication (all endpoints require valid token)
- User-scoped data isolation (all queries filter by authenticated user_id)
- Input validation via Pydantic schemas
- Proper HTTP status codes and error handling
- OpenAPI documentation
- Comprehensive logging for monitoring and debugging
"""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ...auth.dependencies import get_current_user
from ...auth.jwt_handler import AuthorizationError
from ...database.connection import get_session
from ...models.task import Task
from ...schemas.auth import AuthUser
from ...schemas.task import TaskCreate, TaskUpdate, TaskComplete, TaskResponse


# Configure logger for this module
logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Creates a new task for the authenticated user",
    tags=["Tasks"],
)
def create_task(
    task_data: TaskCreate,
    session: Session = Depends(get_session),
    current_user: AuthUser = Depends(get_current_user),
) -> Task:
    """
    Create a new task for the authenticated user.

    Args:
        task_data: Task creation data (title, optional description)
        session: Database session (injected)
        current_user: Authenticated user from JWT token (injected)

    Returns:
        Task: Created task with generated ID and timestamps

    Raises:
        HTTPException 401: Missing or invalid JWT token
        HTTPException 422: Validation error (handled by FastAPI/Pydantic)

    Security:
        Requires valid JWT token in Authorization: Bearer <token> header.
        Task is automatically assigned to the authenticated user.
        User cannot create tasks for other users.

    Example:
        POST /api/tasks
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
        {
            "title": "Buy groceries",
            "description": "Milk, eggs, bread"
        }

        Response (201):
        {
            "id": 1,
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
            "completed": false,
            "user_id": "user123",
            "created_at": "2026-01-31T10:00:00Z",
            "updated_at": "2026-01-31T10:00:00Z"
        }
    """
    logger.info(f"Creating task for user_id={current_user.user_id}, title='{task_data.title[:50]}'")

    # Create task instance with user_id from authenticated user (NEVER trust request body)
    task = Task(
        title=task_data.title,
        description=task_data.description,
        user_id=current_user.user_id,  # Use authenticated user's ID
        completed=False,  # New tasks are always incomplete
    )

    # Persist to database
    session.add(task)
    session.commit()
    session.refresh(task)  # Load generated ID and timestamps

    logger.info(f"Task created successfully: task_id={task.id}, user_id={current_user.user_id}")
    return task


@router.get(
    "/tasks",
    response_model=List[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="List all tasks for authenticated user",
    description="Retrieves all tasks belonging to the authenticated user, ordered by creation date (oldest first)",
    tags=["Tasks"],
)
def list_tasks(
    session: Session = Depends(get_session),
    current_user: AuthUser = Depends(get_current_user),
) -> List[Task]:
    """
    List all tasks for the authenticated user.

    Args:
        session: Database session (injected)
        current_user: Authenticated user from JWT token (injected)

    Returns:
        List[Task]: List of tasks (empty array if no tasks)

    Raises:
        HTTPException 401: Missing or invalid JWT token

    User Isolation:
        Only returns tasks where task.user_id matches the authenticated user's ID.
        Cross-user access is prevented at the query level.

    Security:
        Requires valid JWT token in Authorization: Bearer <token> header.
        Users can only see their own tasks.

    Example:
        GET /api/tasks
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

        Response (200):
        [
            {
                "id": 1,
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": false,
                "user_id": "user123",
                "created_at": "2026-01-31T10:00:00Z",
                "updated_at": "2026-01-31T10:00:00Z"
            },
            {
                "id": 2,
                "title": "Finish report",
                "description": null,
                "completed": true,
                "user_id": "user123",
                "created_at": "2026-01-31T11:00:00Z",
                "updated_at": "2026-01-31T12:00:00Z"
            }
        ]
    """
    logger.info(f"Listing tasks for user_id={current_user.user_id}")

    # Query tasks filtered by authenticated user_id, ordered by creation date
    statement = (
        select(Task)
        .where(Task.user_id == current_user.user_id)
        .order_by(Task.created_at)  # Oldest first
    )
    tasks = session.exec(statement).all()

    logger.info(f"Retrieved {len(tasks)} tasks for user_id={current_user.user_id}")
    return tasks


@router.get(
    "/tasks/{id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a specific task",
    description="Retrieves a single task by ID for the authenticated user",
    tags=["Tasks"],
)
def get_task(
    id: int,
    session: Session = Depends(get_session),
    current_user: AuthUser = Depends(get_current_user),
) -> Task:
    """
    Get a single task by ID for the authenticated user.

    Args:
        id: Task identifier
        session: Database session (injected)
        current_user: Authenticated user from JWT token (injected)

    Returns:
        Task: Task object if found and owned by authenticated user

    Raises:
        HTTPException 401: Missing or invalid JWT token
        HTTPException 403: Task not found or belongs to different user

    User Isolation:
        Returns 403 Forbidden if task doesn't exist OR belongs to a different user.
        This prevents information leakage about task existence while clearly
        indicating an authorization failure.

    Security:
        Requires valid JWT token in Authorization: Bearer <token> header.
        Users can only access their own tasks.

    Example:
        GET /api/tasks/1
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

        Response (200):
        {
            "id": 1,
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
            "completed": false,
            "user_id": "user123",
            "created_at": "2026-01-31T10:00:00Z",
            "updated_at": "2026-01-31T10:00:00Z"
        }

        Response (403) - Task doesn't exist or belongs to different user:
        {
            "detail": "Access denied"
        }
    """
    logger.info(f"Retrieving task: task_id={id}, user_id={current_user.user_id}")

    # Query task filtered by BOTH id AND authenticated user_id (composite index optimization)
    statement = select(Task).where(Task.id == id, Task.user_id == current_user.user_id)
    task = session.exec(statement).first()

    # Return 403 if task doesn't exist or belongs to different user
    # (Don't distinguish between these cases to prevent information leakage)
    if task is None:
        logger.warning(f"Authorization failed - GET task: task_id={id}, user_id={current_user.user_id}, operation=GET")
        raise AuthorizationError(detail="Access denied")

    logger.info(f"Task retrieved successfully: task_id={id}, user_id={current_user.user_id}")
    return task


@router.put(
    "/tasks/{id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a task",
    description="Updates the title and/or description of an existing task",
    tags=["Tasks"],
)
def update_task(
    id: int,
    task_data: TaskUpdate,
    session: Session = Depends(get_session),
    current_user: AuthUser = Depends(get_current_user),
) -> Task:
    """
    Update an existing task's title and/or description.

    Args:
        id: Task identifier
        task_data: Task update data (optional title, optional description)
        session: Database session (injected)
        current_user: Authenticated user from JWT token (injected)

    Returns:
        Task: Updated task with new updated_at timestamp

    Raises:
        HTTPException 401: Missing or invalid JWT token
        HTTPException 403: Task not found or belongs to different user
        HTTPException 422: Validation error (handled by FastAPI/Pydantic)

    User Isolation:
        Only allows updating tasks owned by the authenticated user.
        Returns 403 Forbidden for cross-user access attempts.

    Security:
        Requires valid JWT token in Authorization: Bearer <token> header.
        Users can only update their own tasks.

    Timestamp Handling:
        The updated_at field is automatically updated by SQLModel's onupdate trigger.

    Example:
        PUT /api/tasks/1
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
        {
            "title": "Buy groceries and milk",
            "description": "Updated shopping list"
        }

        Response (200):
        {
            "id": 1,
            "title": "Buy groceries and milk",
            "description": "Updated shopping list",
            "completed": false,
            "user_id": "user123",
            "created_at": "2026-01-31T10:00:00Z",
            "updated_at": "2026-01-31T14:00:00Z"
        }

        Response (403) - Task doesn't exist or belongs to different user:
        {
            "detail": "Access denied"
        }
    """
    logger.info(f"Updating task: task_id={id}, user_id={current_user.user_id}")

    # Query task filtered by BOTH id AND authenticated user_id (user isolation)
    statement = select(Task).where(Task.id == id, Task.user_id == current_user.user_id)
    task = session.exec(statement).first()

    # Return 403 if task doesn't exist or belongs to different user
    if task is None:
        logger.warning(f"Authorization failed - PUT task: task_id={id}, user_id={current_user.user_id}, operation=PUT")
        raise AuthorizationError(detail="Access denied")

    # Update fields if provided (partial update support)
    updated_fields = []
    if task_data.title is not None:
        task.title = task_data.title
        updated_fields.append("title")
    if task_data.description is not None:
        task.description = task_data.description
        updated_fields.append("description")

    # Persist changes (updated_at is automatically updated by SQLModel)
    session.add(task)
    session.commit()
    session.refresh(task)  # Reload to get updated timestamp

    logger.info(f"Task updated successfully: task_id={id}, user_id={current_user.user_id}, fields={updated_fields}")
    return task


@router.patch(
    "/tasks/{id}/complete",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Toggle task completion status",
    description="Marks a task as completed or incomplete",
    tags=["Tasks"],
)
def toggle_task_completion(
    id: int,
    completion_data: TaskComplete,
    session: Session = Depends(get_session),
    current_user: AuthUser = Depends(get_current_user),
) -> Task:
    """
    Toggle a task's completion status.

    Args:
        id: Task identifier
        completion_data: Completion status data (completed boolean)
        session: Database session (injected)
        current_user: Authenticated user from JWT token (injected)

    Returns:
        Task: Updated task with new completion status and updated_at timestamp

    Raises:
        HTTPException 401: Missing or invalid JWT token
        HTTPException 403: Task not found or belongs to different user
        HTTPException 422: Validation error (handled by FastAPI/Pydantic)

    User Isolation:
        Only allows updating tasks owned by the authenticated user.
        Returns 403 Forbidden for cross-user access attempts.

    Security:
        Requires valid JWT token in Authorization: Bearer <token> header.
        Users can only update their own tasks.

    Timestamp Handling:
        The updated_at field is automatically updated by SQLModel's onupdate trigger.

    Example:
        PATCH /api/tasks/1/complete
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
        {
            "completed": true
        }

        Response (200):
        {
            "id": 1,
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
            "completed": true,
            "user_id": "user123",
            "created_at": "2026-01-31T10:00:00Z",
            "updated_at": "2026-01-31T15:00:00Z"
        }

        Response (403) - Task doesn't exist or belongs to different user:
        {
            "detail": "Access denied"
        }
    """
    logger.info(f"Toggling task completion: task_id={id}, user_id={current_user.user_id}, completed={completion_data.completed}")

    # Query task filtered by BOTH id AND authenticated user_id (user isolation)
    statement = select(Task).where(Task.id == id, Task.user_id == current_user.user_id)
    task = session.exec(statement).first()

    # Return 403 if task doesn't exist or belongs to different user
    if task is None:
        logger.warning(f"Authorization failed - PATCH task completion: task_id={id}, user_id={current_user.user_id}, operation=PATCH")
        raise AuthorizationError(detail="Access denied")

    # Update completion status
    old_status = task.completed
    task.completed = completion_data.completed

    # Persist changes (updated_at is automatically updated by SQLModel)
    session.add(task)
    session.commit()
    session.refresh(task)  # Reload to get updated timestamp

    logger.info(f"Task completion toggled: task_id={id}, user_id={current_user.user_id}, {old_status} -> {task.completed}")
    return task


@router.delete(
    "/tasks/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Permanently deletes a task (hard delete, no recovery)",
    tags=["Tasks"],
)
def delete_task(
    id: int,
    session: Session = Depends(get_session),
    current_user: AuthUser = Depends(get_current_user),
) -> None:
    """
    Delete a task permanently (hard delete).

    Args:
        id: Task identifier
        session: Database session (injected)
        current_user: Authenticated user from JWT token (injected)

    Returns:
        None: 204 No Content on success

    Raises:
        HTTPException 401: Missing or invalid JWT token
        HTTPException 403: Task not found or belongs to different user

    User Isolation:
        Only allows deleting tasks owned by the authenticated user.
        Returns 403 Forbidden for cross-user access attempts.

    Security:
        Requires valid JWT token in Authorization: Bearer <token> header.
        Users can only delete their own tasks.

    Hard Delete:
        This is a permanent deletion - the task is removed from the database
        and cannot be recovered. No soft delete or archiving is performed.

    Example:
        DELETE /api/tasks/1
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

        Response (204): No content (empty response body)

        Response (403) - Task doesn't exist or belongs to different user:
        {
            "detail": "Access denied"
        }
    """
    logger.info(f"Deleting task: task_id={id}, user_id={current_user.user_id}")

    # Query task filtered by BOTH id AND authenticated user_id (user isolation)
    statement = select(Task).where(Task.id == id, Task.user_id == current_user.user_id)
    task = session.exec(statement).first()

    # Return 403 if task doesn't exist or belongs to different user
    if task is None:
        logger.warning(f"Authorization failed - DELETE task: task_id={id}, user_id={current_user.user_id}, operation=DELETE")
        raise AuthorizationError(detail="Access denied")

    # Hard delete: permanently remove from database
    task_title = task.title[:50]  # Store for logging before deletion
    session.delete(task)
    session.commit()

    logger.info(f"Task deleted successfully: task_id={id}, user_id={current_user.user_id}, title='{task_title}'")
    # Return None for 204 No Content response
    return None
