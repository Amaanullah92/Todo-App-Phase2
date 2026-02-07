---
title: TODO Backend API
emoji: ✅
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
license: mit
app_port: 7860
---

# TODO Backend API

FastAPI backend for the TODO application with JWT authentication and PostgreSQL database.

## Features

- RESTful API for task management (CRUD operations)
- JWT token authentication with Better Auth integration
- User-scoped data isolation
- PostgreSQL database with Neon Serverless
- Automatic API documentation (Swagger UI)

## API Documentation

Once deployed, visit:
- Swagger UI: `https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE/docs`
- ReDoc: `https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE/redoc`
- Health Check: `https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE/health`

## Environment Variables

Configure these in your Space settings:

- `DATABASE_URL`: PostgreSQL connection string from Neon
- `BETTER_AUTH_SECRET`: Secret key for JWT token verification (must match frontend)
- `ENVIRONMENT`: Set to `production`
- `LOG_LEVEL`: Set to `INFO`

## Endpoints

- `GET /health` - Health check endpoint
- `GET /api/tasks` - List all tasks for authenticated user
- `POST /api/tasks` - Create a new task
- `GET /api/tasks/{id}` - Get task by ID
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

All task endpoints require JWT authentication via `Authorization: Bearer <token>` header.

## Tech Stack

- FastAPI 0.109+
- SQLModel 0.0.14
- PostgreSQL (Neon Serverless)
- PyJWT 2.8+
- Uvicorn (ASGI server)

## Local Development

```bash
cd backend
pip install -r requirements.txt
uvicorn backend.src.api.main:app --reload
```

## License

MIT
