# Deployment Guide - Hugging Face + Vercel

This guide covers deploying the TODO application with:
- **Frontend (Next.js)** → Vercel
- **Backend (FastAPI)** → Hugging Face Spaces
- **Database (PostgreSQL)** → Neon (already configured)

## Prerequisites

- [x] Vercel account (https://vercel.com)
- [x] Hugging Face account (https://huggingface.co)
- [x] Neon database already set up
- [x] Git repository (optional for Hugging Face)

---

## Part 1: Deploy Backend to Hugging Face Spaces

### Step 1: Create a New Space

1. Go to https://huggingface.co/spaces
2. Click **"Create new Space"**
3. Configure the Space:
   - **Owner**: Your username or organization
   - **Space name**: `todo-backend-api` (or your preferred name)
   - **License**: MIT
   - **Select SDK**: Docker
   - **Space hardware**: CPU basic (free)
   - **Visibility**: Public or Private

### Step 2: Upload Backend Files

You have two options:

#### Option A: Git Push (Recommended)

```bash
# Add Hugging Face remote
cd backend
git init
git remote add space https://huggingface.co/spaces/YOUR_USERNAME/todo-backend-api
git add .
git commit -m "Initial backend deployment"
git push space main
```

#### Option B: Web Upload

1. In your Space, click **"Files"** tab
2. Upload these files from the `backend/` directory:
   - `Dockerfile`
   - `requirements.txt`
   - `README.md`
   - All Python files and directories (`src/`, `backend/`, etc.)

### Step 3: Configure Environment Variables

1. In your Space, go to **"Settings"** tab
2. Scroll to **"Repository secrets"**
3. Add these secrets:

```bash
DATABASE_URL=postgresql://user:password@ep-xxx.neon.tech/neondb
BETTER_AUTH_SECRET=your-secret-key-min-32-chars-MUST-MATCH-FRONTEND
ENVIRONMENT=production
LOG_LEVEL=INFO
```

**CRITICAL**: The `BETTER_AUTH_SECRET` must be the same for both frontend and backend!

### Step 4: Wait for Deployment

1. Hugging Face will automatically build and deploy your Docker container
2. Check the **"Logs"** tab to monitor build progress (5-10 minutes)
3. Once deployed, your backend will be available at:
   ```
   https://YOUR_USERNAME-todo-backend-api.hf.space
   ```

### Step 5: Test Backend

```bash
# Health check
curl https://YOUR_USERNAME-todo-backend-api.hf.space/health
# Expected: {"status":"healthy"}

# API documentation
# Visit: https://YOUR_USERNAME-todo-backend-api.hf.space/docs
```

---

## Part 2: Deploy Frontend to Vercel

### Step 1: Deploy via Vercel Dashboard

1. Go to https://vercel.com/dashboard
2. Click **"Add New..."** → **"Project"**
3. Import your Git repository
4. Configure project:
   - **Framework Preset**: Next.js
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `.next`
   - **Install Command**: `npm install`

### Step 2: Configure Frontend Environment Variables

In Vercel project settings → Environment Variables, add:

```bash
# Backend API URL (use your Hugging Face Space URL)
NEXT_PUBLIC_API_URL=https://YOUR_USERNAME-todo-backend-api.hf.space

# Frontend URL (will be provided by Vercel after first deploy)
NEXT_PUBLIC_APP_URL=https://your-app.vercel.app

# Better Auth Secret (MUST match backend)
BETTER_AUTH_SECRET=your-secret-key-min-32-chars-MUST-MATCH-BACKEND

# Database URL (same Neon database)
DATABASE_URL=postgresql://user:password@ep-xxx.neon.tech/neondb
```

**IMPORTANT**:
- Set these for **Production**, **Preview**, and **Development** environments
- The `BETTER_AUTH_SECRET` MUST be identical to the backend value

### Step 3: Deploy Frontend

1. Click **"Deploy"**
2. Wait for deployment (2-5 minutes)
3. Note your frontend URL: `https://your-app.vercel.app`
4. Update `NEXT_PUBLIC_APP_URL` with your actual Vercel URL
5. Redeploy to apply the updated environment variable

---

## Part 3: Update CORS Configuration

After deployment, update the backend CORS settings to allow your Vercel domain.

Edit `backend/src/api/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-app.vercel.app",  # Your Vercel domain
        "http://localhost:3000"  # Keep for local development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Commit and push to trigger redeployment on Hugging Face:

```bash
cd backend
git add src/api/main.py
git commit -m "Update CORS for production"
git push space main
```

---

## Part 4: Verify Deployment

### Backend Health Check

```bash
curl https://YOUR_USERNAME-todo-backend-api.hf.space/health
# Expected: {"status":"healthy"}
```

### Backend API Documentation

Visit: `https://YOUR_USERNAME-todo-backend-api.hf.space/docs`

### Frontend Application

1. Visit: `https://your-app.vercel.app`
2. Sign up with a new account
3. Create a task
4. Verify task appears in list

---

## Environment Variables Summary

### Backend (Hugging Face Spaces)
```bash
DATABASE_URL=postgresql://user:password@ep-xxx.neon.tech/neondb
BETTER_AUTH_SECRET=your-secret-key-min-32-chars
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Frontend (Vercel)
```bash
NEXT_PUBLIC_API_URL=https://YOUR_USERNAME-todo-backend-api.hf.space
NEXT_PUBLIC_APP_URL=https://your-app.vercel.app
BETTER_AUTH_SECRET=your-secret-key-min-32-chars
DATABASE_URL=postgresql://user:password@ep-xxx.neon.tech/neondb
```

**CRITICAL**: `BETTER_AUTH_SECRET` must be identical in both environments!

---

## Hugging Face Spaces Limitations

### Free Tier Constraints

- **CPU only** (no GPU)
- **Sleep after inactivity** (15 minutes of no requests)
- **Cold start time** (10-30 seconds when waking from sleep)
- **2 vCPU, 16 GB RAM** (sufficient for this application)

### Persistent Spaces (Paid)

If you need 24/7 availability without sleep:
- Upgrade to **Persistent Space** ($0.60/hour for CPU basic)
- Go to Space Settings → Hardware → Enable "Always On"

---

## Troubleshooting

### Issue: "Failed to fetch" errors in frontend

**Solution**: Check that `NEXT_PUBLIC_API_URL` points to your Hugging Face Space URL.

### Issue: "Invalid token" or authentication errors

**Solution**: Verify `BETTER_AUTH_SECRET` is identical in both frontend and backend.

### Issue: Backend shows "Database error"

**Solution**: Verify `DATABASE_URL` is correct and Neon database is accessible.

### Issue: Space build fails

**Solution**:
1. Check Space logs for errors
2. Verify all files are uploaded correctly
3. Ensure `Dockerfile` and `requirements.txt` are in the root of the Space

### Issue: CORS errors in browser console

**Solution**: Update backend CORS configuration to include your Vercel domain.

### Issue: Space is sleeping/slow to respond

**Solution**:
- First request after sleep takes 10-30 seconds (cold start)
- Consider upgrading to Persistent Space for 24/7 availability
- Or use a service like UptimeRobot to ping your backend every 10 minutes

---

## Cost Estimate

- **Vercel**: Free tier (sufficient for hobby projects)
- **Hugging Face Spaces**: Free tier (CPU basic, may sleep after inactivity)
- **Neon**: Free tier (3 GB storage, 1 compute unit)

**Total**: $0/month for hobby use

**Optional Upgrades**:
- Hugging Face Persistent Space: ~$432/month ($0.60/hour)
- Vercel Pro: $20/month
- Neon Pro: $19/month

---

## Alternative: Keep Space Awake (Free)

To prevent your Space from sleeping, use a free uptime monitoring service:

1. Sign up for **UptimeRobot** (https://uptimerobot.com) - Free
2. Create a new monitor:
   - **Type**: HTTP(s)
   - **URL**: `https://YOUR_USERNAME-todo-backend-api.hf.space/health`
   - **Interval**: 10 minutes
3. This will ping your backend every 10 minutes, keeping it awake

---

## Next Steps

1. Set up custom domain (optional)
2. Configure monitoring and alerts
3. Set up CI/CD for automatic deployments
4. Add production logging and error tracking
5. Implement rate limiting for API endpoints
6. Consider upgrading to Persistent Space for production use

---

## Support

- Vercel Docs: https://vercel.com/docs
- Hugging Face Spaces Docs: https://huggingface.co/docs/hub/spaces
- Neon Docs: https://neon.tech/docs

---

## Quick Start Commands

### Deploy Backend to Hugging Face

```bash
cd backend
git init
git remote add space https://huggingface.co/spaces/YOUR_USERNAME/todo-backend-api
git add .
git commit -m "Deploy backend to Hugging Face"
git push space main
```

### Deploy Frontend to Vercel

```bash
cd frontend
vercel --prod
```

Or use the Vercel dashboard for a guided setup.
