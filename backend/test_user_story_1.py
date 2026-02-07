"""
Verification script for User Story 1: Create and View Tasks

This script tests the three endpoints implemented in tasks T012-T017:
- POST /api/{user_id}/tasks (create task)
- GET /api/{user_id}/tasks (list tasks)
- GET /api/{user_id}/tasks/{id} (get single task)

Requirements:
- FastAPI server must be running (uvicorn backend.src.api.main:app)
- DATABASE_URL must be configured in .env
- Database tables must be initialized

Usage:
    python backend/test_user_story_1.py
"""

import httpx
import sys
from typing import Dict, Any


BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test_user_123"


def print_test(name: str):
    """Print test section header."""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print('='*60)


def print_result(success: bool, message: str):
    """Print test result."""
    status = "✓ PASS" if success else "✗ FAIL"
    print(f"{status}: {message}")


def test_create_task(client: httpx.Client) -> Dict[str, Any]:
    """Test POST /api/{user_id}/tasks endpoint."""
    print_test("Create Task (POST)")

    task_data = {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread"
    }

    try:
        response = client.post(
            f"{BASE_URL}/api/{TEST_USER_ID}/tasks",
            json=task_data
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 201:
            task = response.json()
            checks = [
                (task.get("id") is not None, "Task has ID"),
                (task.get("title") == "Buy groceries", "Title matches"),
                (task.get("description") == "Milk, eggs, bread", "Description matches"),
                (task.get("completed") == False, "Task is not completed"),
                (task.get("user_id") == TEST_USER_ID, "User ID matches"),
                (task.get("created_at") is not None, "Has created_at timestamp"),
                (task.get("updated_at") is not None, "Has updated_at timestamp"),
            ]

            for check, message in checks:
                print_result(check, message)

            return task
        else:
            print_result(False, f"Expected 201, got {response.status_code}")
            return None

    except Exception as e:
        print_result(False, f"Exception: {str(e)}")
        return None


def test_list_tasks(client: httpx.Client, expected_count: int = 1):
    """Test GET /api/{user_id}/tasks endpoint."""
    print_test("List Tasks (GET)")

    try:
        response = client.get(f"{BASE_URL}/api/{TEST_USER_ID}/tasks")

        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 200:
            tasks = response.json()
            checks = [
                (isinstance(tasks, list), "Response is a list"),
                (len(tasks) >= expected_count, f"Has at least {expected_count} task(s)"),
            ]

            if len(tasks) > 0:
                task = tasks[0]
                checks.extend([
                    (task.get("id") is not None, "First task has ID"),
                    (task.get("user_id") == TEST_USER_ID, "First task belongs to user"),
                ])

            for check, message in checks:
                print_result(check, message)

        else:
            print_result(False, f"Expected 200, got {response.status_code}")

    except Exception as e:
        print_result(False, f"Exception: {str(e)}")


def test_get_task(client: httpx.Client, task_id: int):
    """Test GET /api/{user_id}/tasks/{id} endpoint."""
    print_test("Get Single Task (GET)")

    try:
        response = client.get(f"{BASE_URL}/api/{TEST_USER_ID}/tasks/{task_id}")

        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 200:
            task = response.json()
            checks = [
                (task.get("id") == task_id, "Task ID matches"),
                (task.get("user_id") == TEST_USER_ID, "User ID matches"),
                (task.get("title") is not None, "Has title"),
            ]

            for check, message in checks:
                print_result(check, message)

        else:
            print_result(False, f"Expected 200, got {response.status_code}")

    except Exception as e:
        print_result(False, f"Exception: {str(e)}")


def test_user_isolation(client: httpx.Client, task_id: int):
    """Test user isolation - different user should get 404."""
    print_test("User Isolation (Cross-User Access)")

    different_user = "different_user_456"

    try:
        response = client.get(f"{BASE_URL}/api/{different_user}/tasks/{task_id}")

        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 404:
            print_result(True, "Cross-user access correctly returns 404")
        else:
            print_result(False, f"Expected 404, got {response.status_code} (security issue!)")

    except Exception as e:
        print_result(False, f"Exception: {str(e)}")


def test_validation_errors(client: httpx.Client):
    """Test input validation."""
    print_test("Input Validation")

    # Test empty title
    try:
        response = client.post(
            f"{BASE_URL}/api/{TEST_USER_ID}/tasks",
            json={"title": ""}
        )

        print(f"Empty title - Status Code: {response.status_code}")
        if response.status_code == 422:
            print_result(True, "Empty title rejected with 422")
        else:
            print_result(False, f"Expected 422, got {response.status_code}")

    except Exception as e:
        print_result(False, f"Exception: {str(e)}")

    # Test whitespace-only title
    try:
        response = client.post(
            f"{BASE_URL}/api/{TEST_USER_ID}/tasks",
            json={"title": "   "}
        )

        print(f"Whitespace title - Status Code: {response.status_code}")
        if response.status_code == 422:
            print_result(True, "Whitespace-only title rejected with 422")
        else:
            print_result(False, f"Expected 422, got {response.status_code}")

    except Exception as e:
        print_result(False, f"Exception: {str(e)}")


def main():
    """Run all User Story 1 tests."""
    print("\n" + "="*60)
    print("USER STORY 1 VERIFICATION: Create and View Tasks")
    print("="*60)

    # Check if server is running
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.get(f"{BASE_URL}/health")
            if response.status_code != 200:
                print("\n✗ ERROR: Server is not responding correctly")
                print("Please start the server: uvicorn backend.src.api.main:app --reload")
                sys.exit(1)
            print("\n✓ Server is running")
    except Exception as e:
        print(f"\n✗ ERROR: Cannot connect to server at {BASE_URL}")
        print(f"Error: {str(e)}")
        print("Please start the server: uvicorn backend.src.api.main:app --reload")
        sys.exit(1)

    # Run tests
    with httpx.Client(timeout=10.0) as client:
        # Test 1: Create a task
        task = test_create_task(client)

        if task:
            task_id = task["id"]

            # Test 2: List tasks
            test_list_tasks(client, expected_count=1)

            # Test 3: Get single task
            test_get_task(client, task_id)

            # Test 4: User isolation
            test_user_isolation(client, task_id)

        # Test 5: Validation errors
        test_validation_errors(client)

    print("\n" + "="*60)
    print("VERIFICATION COMPLETE")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
