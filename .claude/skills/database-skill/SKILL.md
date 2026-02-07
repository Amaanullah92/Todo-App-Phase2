# Database Skill – Create Tables, Migrations & Schema Design

## Description
Design database schemas, create tables, and implement migrations for applications. Ideal for building reliable, scalable databases.

---

## Instructions

### 1. Schema Design
- Identify entities and relationships.
- Define **primary keys** and **foreign keys**.
- Normalize tables (1NF, 2NF, 3NF) to reduce redundancy.

### 2. Table Creation
- Use SQL `CREATE TABLE` statements.
- Define column types (`INT`, `VARCHAR`, `DATE`, etc.).
- Set constraints (`NOT NULL`, `UNIQUE`, `DEFAULT`).

### 3. Migrations
- Use migration tools/frameworks:
  - Node.js: **TypeORM**, **Sequelize**
  - PHP: **Laravel Migrations**
  - Ruby: **ActiveRecord Migrations**
- Version-control your database schema.
- Ensure migrations are reversible (`up` and `down`).

---

## Best Practices
- Name tables in **plural form** (`users`, `orders`).
- Use **meaningful column names** (`first_name` instead of `fname`).
- Keep **column types consistent** with data.
- Always **index columns** used in joins or queries.
- **Document schema changes** in migration files.

---

## Example Structure

### SQL Table Creation
```sql
-- Users table
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  first_name VARCHAR(50) NOT NULL,
  last_name VARCHAR(50) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders table with foreign key
CREATE TABLE orders (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  product_name VARCHAR(100) NOT NULL,
  quantity INT DEFAULT 1,
  order_date DATE,
  FOREIGN KEY (user_id) REFERENCES users(id)
);
