---
name: auth-skill
description: Implement secure authentication with signup, signin, password hashing, JWT tokens, and better auth integration.
---

# Auth Skill – Signup, Signin, Password Hashing, JWT

## Instructions

1. **Signup**
   - Collect user email and password
   - Validate inputs (email format, password strength)
   - Hash password securely (e.g., bcrypt)
   - Store user in database

2. **Signin**
   - Verify email exists
   - Compare hashed password
   - Generate JWT token with expiration
   - Return token to client for session management

3. **Password Hashing**
   - Use a strong hashing algorithm (bcrypt, argon2)
   - Apply salt to each password
   - Never store plain-text passwords

4. **JWT Tokens**
   - Include user ID and role in payload
   - Set expiration (short-lived access token, optional refresh token)
   - Securely store token in HTTP-only cookie or local storage
   - Validate token on protected routes

5. **Better Auth Integration**
   - Support OAuth providers (Google, GitHub)
   - Enable password reset via secure token
   - Implement rate limiting on login attempts
   - Log failed login attempts for monitoring

## Best Practices
- Never log plain-text passwords
- Use environment variables for secret keys
- Follow least-privilege principle for user roles
- Enable HTTPS to protect tokens in transit
- Keep JWT expiration short for security

## Example Structure (Node.js/Express)
```javascript
// Signup Route
app.post('/signup', async (req, res) => {
  const { email, password } = req.body;
  const hashedPassword = await bcrypt.hash(password, 10);
  const user = await User.create({ email, password: hashedPassword });
  res.status(201).json({ message: 'User created', userId: user.id });
});

// Signin Route
app.post('/signin', async (req, res) => {
  const { email, password } = req.body;
  const user = await User.findOne({ email });
  if (!user) return res.status(401).json({ message: 'Invalid credentials' });
  const valid = await bcrypt.compare(password, user.password);
  if (!valid) return res.status(401).json({ message: 'Invalid credentials' });
  const token = jwt.sign({ id: user.id }, process.env.JWT_SECRET, { expiresIn: '1h' });
  res.json({ token });
});
