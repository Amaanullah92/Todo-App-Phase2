# User Table Activation Guide

**Feature**: User table with foreign key constraints
**Status**: ✅ Implementation complete - Ready to activate
**Date**: 2026-02-01

## Quick Summary

The User table has been implemented to provide referential integrity between users and tasks. This ensures data consistency and enables cascading deletes.

**Key Benefits**:
- ✅ Foreign key constraint prevents orphaned tasks
- ✅ Automatic user creation on first authentication
- ✅ Cascading deletes (delete user → tasks deleted)
- ✅ Activity tracking (created_at, last_seen)
- ✅ Foundation for future user features

## What Was Implemented

### New Files Created
1. `backend/src/models/user.py` - User model
2. `backend/src/database/migrate_add_users_table.py` - Migration script
3. `specs/002-auth-user-isolation/USER_TABLE_IMPLEMENTATION.md` - Full documentation

### Files Modified
1. `backend/src/models/task.py` - Added foreign key constraint
2. `backend/src/models/__init__.py` - Export User model
3. `backend/src/auth/dependencies.py` - Auto-create/update users
4. `backend/src/database/init_db.py` - Include User model
5. `backend/README.md` - Updated documentation

## Activation Steps

### Option 1: New Database (Recommended for Fresh Start)

If you're starting fresh or can recreate your database:

```bash
# 1. Navigate to project root
cd "/mnt/c/Users/mrama/OneDrive/Desktop/TODO-HACKATHON/PHASE 2"

# 2. Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Drop existing tables (WARNING: This deletes all data!)
# Only do this if you're okay losing existing data
python -c "
from backend.src.database.connection import create_db_engine
from sqlmodel import SQLModel
engine = create_db_engine()
SQLModel.metadata.drop_all(engine)
print('✓ All tables dropped')
"

# 4. Create tables with User table included
python backend/src/database/init_db.py

# 5. Restart server
uvicorn backend.src.api.main:app --reload
```

### Option 2: Existing Database (Preserves Data)

If you have existing tasks and want to keep them:

```bash
# 1. Navigate to project root
cd "/mnt/c/Users/mrama/OneDrive/Desktop/TODO-HACKATHON/PHASE 2"

# 2. Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Run migration script
python backend/src/database/migrate_add_users_table.py

# Expected output:
# [1/5] Checking if users table already exists...
# [2/5] Creating users table...
# [3/5] Creating index on users.email...
# [4/5] Migrating existing tasks (creating user records)...
# [5/5] Adding foreign key constraint...
# ✓ Migration completed successfully!

# 4. Restart server
uvicorn backend.src.api.main:app --reload
```

## Verification Steps

### 1. Check Database Schema

```bash
# Connect to your database
psql $DATABASE_URL

# List tables
\dt

# Expected output:
#  Schema |  Name  | Type  |  Owner
# --------+--------+-------+---------
#  public | tasks  | table | ...
#  public | users  | table | ...

# Check users table structure
\d users

# Check foreign key constraint
\d tasks
# Should show: Foreign-key constraints:
#   "tasks_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
```

### 2. Test User Auto-Creation

```bash
# 1. Get a JWT token from Better Auth (first-time user)
TOKEN="<YOUR_JWT_TOKEN>"

# 2. Make an API request
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# 3. Check if user was created
psql $DATABASE_URL -c "SELECT id, email, created_at, last_seen FROM users;"

# Expected: User record should exist with your user_id and email from JWT
```

### 3. Test Last Seen Update

```bash
# Make another request with the same token
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# Check last_seen timestamp (should be updated)
psql $DATABASE_URL -c "SELECT id, email, last_seen FROM users;"
```

### 4. Test Cascading Delete

```bash
# 1. Create a task
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Task"}'

# 2. Verify task exists
psql $DATABASE_URL -c "SELECT id, title, user_id FROM tasks;"

# 3. Delete the user (this will cascade to tasks)
psql $DATABASE_URL -c "DELETE FROM users WHERE id = '<YOUR_USER_ID>';"

# 4. Verify tasks are automatically deleted
psql $DATABASE_URL -c "SELECT id, title, user_id FROM tasks WHERE user_id = '<YOUR_USER_ID>';"
# Expected: 0 rows (tasks automatically deleted)
```

### 5. Test Foreign Key Constraint

```bash
# Try to create a task with invalid user_id (should fail)
psql $DATABASE_URL -c "
  INSERT INTO tasks (title, user_id, completed, created_at, updated_at)
  VALUES ('Invalid Task', 'nonexistent-user', false, NOW(), NOW());
"

# Expected error:
# ERROR: insert or update on table "tasks" violates foreign key constraint "tasks_user_id_fkey"
# DETAIL: Key (user_id)=(nonexistent-user) is not present in table "users".
```

## Troubleshooting

### Issue: Migration script fails with "relation already exists"

**Cause**: Users table already exists

**Solution**: Skip migration, table is already created
```bash
# Just restart the server
uvicorn backend.src.api.main:app --reload
```

### Issue: Foreign key constraint violation on existing tasks

**Cause**: Existing tasks reference user_ids that don't exist in users table

**Solution**: Migration script automatically creates placeholder users
```bash
# Re-run migration script
python backend/src/database/migrate_add_users_table.py
```

### Issue: Import errors after update

**Cause**: Python path or module imports need refresh

**Solution**: Restart Python environment
```bash
# Deactivate and reactivate virtual environment
deactivate
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Restart server
uvicorn backend.src.api.main:app --reload
```

## Rollback Instructions

If you need to revert to the previous implementation (no User table):

```bash
# 1. Connect to database
psql $DATABASE_URL

# 2. Remove foreign key constraint
ALTER TABLE tasks DROP CONSTRAINT IF EXISTS tasks_user_id_fkey;

# 3. Drop users table
DROP TABLE IF EXISTS users;

# 4. Revert code changes (use git)
cd "/mnt/c/Users/mrama/OneDrive/Desktop/TODO-HACKATHON/PHASE 2"
git checkout backend/src/models/task.py
git checkout backend/src/models/__init__.py
git checkout backend/src/auth/dependencies.py
git checkout backend/src/database/init_db.py
git clean -fd backend/src/models/user.py
git clean -fd backend/src/database/migrate_add_users_table.py

# 5. Restart server
uvicorn backend.src.api.main:app --reload
```

## What Happens After Activation

### User Authentication Flow (Updated)

```
1. User logs in via Better Auth (frontend)
   ↓
2. JWT token issued with user_id and email
   ↓
3. User makes API request with token
   ↓
4. Backend verifies token signature and expiration
   ↓
5. Backend checks if user exists in database
   ↓
6a. First time: Create user record (id, email, timestamps)
6b. Existing: Update last_seen timestamp
   ↓
7. Return AuthUser object to endpoint
   ↓
8. Endpoint filters tasks by user_id
```

### Database Behavior (Updated)

**Before** (No User Table):
- Tasks have user_id field (string)
- No referential integrity
- Orphaned tasks possible if user deleted from Better Auth
- Manual cleanup required

**After** (With User Table):
- Users table maintains user references
- Foreign key constraint: tasks.user_id → users.id
- Automatic user creation on first auth
- Cascading deletes: Delete user → tasks deleted automatically
- Activity tracking: created_at, last_seen

## Next Steps After Activation

1. **Test Authentication**: Verify users are created automatically
2. **Monitor Logs**: Check for any errors during user creation
3. **Update Frontend**: No changes needed (transparent to frontend)
4. **Consider Webhooks**: Set up Better Auth webhooks for user deletion
5. **Add User Endpoints**: Consider adding GET /users/me for user profile

## Documentation

- **Full Implementation Details**: `specs/002-auth-user-isolation/USER_TABLE_IMPLEMENTATION.md`
- **API Documentation**: `backend/README.md` (updated with user lifecycle)
- **Database Schema**: See USER_TABLE_IMPLEMENTATION.md

## Support

If you encounter issues:
1. Check server logs for error messages
2. Verify DATABASE_URL is correct
3. Ensure BETTER_AUTH_SECRET is set
4. Review USER_TABLE_IMPLEMENTATION.md for detailed information
5. Check database schema with `\d users` and `\d tasks`

---

**Status**: ✅ Ready to activate - Choose Option 1 (fresh start) or Option 2 (preserve data)
