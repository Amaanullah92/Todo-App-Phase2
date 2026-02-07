# User Table Implementation Summary

**Date**: 2026-02-01
**Feature**: User table with foreign key constraints for referential integrity
**Status**: ✅ Complete

## Overview

Added a User table to the database to provide referential integrity between tasks and users. This ensures data consistency and enables cascading deletes when users are removed.

## Motivation

**Previous Approach** (No User Table):
- Tasks had `user_id` field (string) without foreign key constraint
- Better Auth was the only source of user data
- No referential integrity - orphaned tasks possible
- No cascading deletes

**New Approach** (With User Table):
- Users table maintains minimal user references
- Foreign key constraint: `tasks.user_id -> users.id`
- Automatic user creation on first authentication
- Cascading deletes: Delete user → tasks automatically deleted
- Better Auth remains the authoritative source for user data

## Implementation Details

### 1. User Model

**File**: `backend/src/models/user.py`

```python
class User(SQLModel, table=True):
    id: str                    # Primary key (from JWT)
    email: str                 # Indexed for lookups
    created_at: datetime       # First authentication timestamp
    last_seen: datetime        # Most recent authentication
    is_active: bool            # Soft delete flag
```

**Purpose**: Minimal user reference for database integrity

### 2. Task Model Update

**File**: `backend/src/models/task.py`

**Change**: Added foreign key constraint
```python
user_id: str = Field(
    foreign_key="users.id",  # NEW: Foreign key constraint
    index=True
)
```

**Effect**: Database enforces that every task must belong to a valid user

### 3. Authentication Flow Update

**File**: `backend/src/auth/dependencies.py`

**New Behavior**:
1. User authenticates with JWT token
2. Token verified and user_id extracted
3. Check if user exists in database
4. **If first time**: Create user record
5. **If existing**: Update last_seen timestamp
6. Return AuthUser object

**Code**:
```python
def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    session: Session = Depends(get_session)  # NEW: Database session
) -> AuthUser:
    # Verify JWT token
    auth_user = verify_jwt_token(token)

    # Ensure user exists (create if first time)
    user = session.exec(
        select(User).where(User.id == auth_user.user_id)
    ).first()

    if not user:
        user = User(id=auth_user.user_id, email=auth_user.email)
        session.add(user)
        session.commit()
    else:
        user.last_seen = datetime.utcnow()
        session.commit()

    return auth_user
```

### 4. Database Migration

**File**: `backend/src/database/migrate_add_users_table.py`

**Migration Steps**:
1. Create users table
2. Create index on email column
3. Migrate existing tasks (create placeholder users)
4. Add foreign key constraint with CASCADE delete

**Usage**:
```bash
python backend/src/database/migrate_add_users_table.py
```

### 5. Database Initialization

**File**: `backend/src/database/init_db.py`

**Updated**: Now imports and creates both User and Task tables

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    id VARCHAR(255) PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE INDEX idx_users_email ON users(email);
```

### Tasks Table (Updated)

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description VARCHAR(2000),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- NEW: Foreign key constraint with cascading delete
    CONSTRAINT tasks_user_id_fkey
        FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_user_id_id ON tasks(user_id, id);
```

## Benefits

### 1. Referential Integrity
- Database enforces that every task belongs to a valid user
- Cannot create tasks with invalid user_id
- Data consistency guaranteed at database level

### 2. Cascading Deletes
- Delete user → all their tasks automatically deleted
- No orphaned tasks in database
- Simplifies user deletion logic

### 3. Activity Tracking
- `created_at`: When user first authenticated
- `last_seen`: Most recent authentication
- Useful for analytics and user engagement metrics

### 4. Soft Deletes
- `is_active` flag allows marking users as deleted without removing data
- Can be used for account suspension or deactivation
- Preserves audit trail

### 5. Future Extensibility
- Easy to add user-specific settings or preferences
- Can add relationships to other entities
- Foundation for user profile features

## User Lifecycle

### First Authentication
```
1. User logs in via Better Auth (frontend)
2. JWT token issued with user_id and email
3. User makes API request with token
4. Backend verifies token
5. Backend checks if user exists in database
6. User NOT found → Create new user record
7. Return AuthUser object
```

### Subsequent Authentications
```
1. User makes API request with token
2. Backend verifies token
3. Backend checks if user exists in database
4. User found → Update last_seen timestamp
5. Return AuthUser object
```

### User Deletion
```
Option 1: Via Better Auth Webhook
1. User deleted in Better Auth
2. Better Auth sends webhook to backend
3. Backend deletes user from database
4. Foreign key CASCADE deletes all user's tasks

Option 2: Manual Deletion (Admin)
1. Admin calls DELETE /users/{user_id}
2. Backend deletes user from database
3. Foreign key CASCADE deletes all user's tasks
```

## Migration Guide

### For New Projects

1. Run database initialization:
```bash
python backend/src/database/init_db.py
```

This creates both users and tasks tables with foreign key constraint.

### For Existing Projects

1. Run migration script:
```bash
python backend/src/database/migrate_add_users_table.py
```

This will:
- Create users table
- Create user records for existing task owners
- Add foreign key constraint

2. Restart FastAPI server:
```bash
uvicorn backend.src.api.main:app --reload
```

3. Test authentication:
```bash
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

## Testing

### Test User Creation on First Auth

```bash
# 1. Get JWT token from Better Auth (first time user)
TOKEN="<NEW_USER_JWT_TOKEN>"

# 2. Make API request
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# 3. Check database - user should be created
psql $DATABASE_URL -c "SELECT * FROM users;"
```

### Test Last Seen Update

```bash
# 1. Make multiple requests with same token
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# 2. Check database - last_seen should be updated
psql $DATABASE_URL -c "SELECT id, email, last_seen FROM users;"
```

### Test Cascading Delete

```bash
# 1. Create tasks for a user
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Task"}'

# 2. Verify tasks exist
psql $DATABASE_URL -c "SELECT * FROM tasks WHERE user_id = 'USER_ID';"

# 3. Delete user
psql $DATABASE_URL -c "DELETE FROM users WHERE id = 'USER_ID';"

# 4. Verify tasks are automatically deleted
psql $DATABASE_URL -c "SELECT * FROM tasks WHERE user_id = 'USER_ID';"
# Should return 0 rows
```

### Test Foreign Key Constraint

```bash
# Try to create task with invalid user_id (should fail)
psql $DATABASE_URL -c "
  INSERT INTO tasks (title, user_id, completed)
  VALUES ('Test', 'invalid-user-id', false);
"
# Expected: ERROR: insert or update on table "tasks" violates foreign key constraint
```

## Files Modified

1. **Created**:
   - `backend/src/models/user.py` - User model
   - `backend/src/database/migrate_add_users_table.py` - Migration script

2. **Modified**:
   - `backend/src/models/task.py` - Added foreign key constraint
   - `backend/src/models/__init__.py` - Export User model
   - `backend/src/auth/dependencies.py` - Auto-create/update users
   - `backend/src/database/init_db.py` - Include User model

## Backward Compatibility

**Breaking Change**: Yes, requires database migration

**Migration Path**:
1. Run migration script to add users table
2. Existing tasks will get placeholder users created
3. Foreign key constraint added
4. No data loss

**Rollback** (if needed):
```sql
-- Remove foreign key constraint
ALTER TABLE tasks DROP CONSTRAINT tasks_user_id_fkey;

-- Drop users table
DROP TABLE users;
```

## Future Enhancements

1. **User Profile Endpoint**: Add GET /users/me for user profile
2. **User Settings**: Add user preferences table
3. **Better Auth Webhooks**: Listen for user deletion events
4. **Admin Endpoints**: Add user management for admins
5. **User Statistics**: Track task counts, completion rates per user

## Conclusion

The User table implementation provides:
- ✅ Referential integrity via foreign key constraints
- ✅ Automatic user creation on first authentication
- ✅ Cascading deletes for data consistency
- ✅ Activity tracking (created_at, last_seen)
- ✅ Foundation for future user-related features

**Status**: Ready for production use after running migration script.
