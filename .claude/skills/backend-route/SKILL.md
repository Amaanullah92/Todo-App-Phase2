---
name: backend-routes
description: Generate backend routes, handle HTTP requests/responses, and connect to a database. Use for building REST APIs.
---

# Backend Routes & DB Connection

## Instructions

1. **Route Structure**
   - Define clear endpoints (GET, POST, PUT, DELETE)
   - Use consistent naming conventions (`/users`, `/products`)
   - Organize routes in separate files/modules

2. **Request & Response Handling**
   - Parse incoming requests (JSON, URL parameters, query)
   - Send appropriate status codes (200, 201, 400, 404, 500)
   - Structure responses consistently (e.g., `{ success: true, data: ... }`)

3. **Database Connection**
   - Connect to SQL or NoSQL DB (MySQL, PostgreSQL, MongoDB)
   - Handle connection errors gracefully
   - Use ORM/ODM if preferred (Sequelize, Prisma, Mongoose)

## Best Practices
- Keep routes modular and maintainable
- Validate request data before DB operations
- Use async/await with error handling
- Follow RESTful conventions
- Secure sensitive data (hash passwords, avoid exposing secrets)

## Example Structure (Express.js + MongoDB)
```javascript
// server.js
import express from 'express';
import mongoose from 'mongoose';
import userRoutes from './routes/userRoutes.js';

const app = express();
app.use(express.json());

mongoose.connect(process.env.MONGO_URI)
  .then(() => console.log('DB connected'))
  .catch(err => console.error('DB connection error:', err));

app.use('/api/users', userRoutes);

app.listen(5000, () => console.log('Server running on port 5000'));
