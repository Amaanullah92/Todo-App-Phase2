# Performance Testing Guide (T030)

## Purpose
Verify that the API can handle 100 concurrent requests with response times under 500ms and no errors.

## Prerequisites

1. **Database Setup**:
   ```bash
   # Ensure database is initialized with tables
   python backend/src/database/init_db.py
   ```

2. **Server Running**:
   ```bash
   # Start server in production mode (not --reload)
   uvicorn backend.src.api.main:app --host 0.0.0.0 --port 8000
   ```

3. **Test Data**:
   ```bash
   # Create some test tasks for realistic testing
   for i in {1..10}; do
     curl -X POST "http://localhost:8000/api/testuser/tasks" \
       -H "Content-Type: application/json" \
       -d "{\"title\": \"Test task $i\", \"description\": \"Performance test data\"}"
   done
   ```

---

## Performance Testing Tools

### Option 1: Apache Bench (ab)

**Installation**:
```bash
# Ubuntu/Debian
sudo apt-get install apache2-utils

# macOS
brew install ab

# Windows (via WSL)
sudo apt-get install apache2-utils
```

**Basic Test - List Tasks**:
```bash
ab -n 1000 -c 100 http://localhost:8000/api/testuser/tasks
```

**Parameters**:
- `-n 1000`: Total number of requests
- `-c 100`: Concurrent requests (100 at a time)

**Expected Output**:
```
Concurrency Level:      100
Time taken for tests:   X.XXX seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      XXXXX bytes
Requests per second:    XXX.XX [#/sec] (mean)
Time per request:       XX.XXX [ms] (mean)
Time per request:       X.XXX [ms] (mean, across all concurrent requests)

Percentage of the requests served within a certain time (ms)
  50%    XXX
  66%    XXX
  75%    XXX
  80%    XXX
  90%    XXX
  95%    XXX
  98%    XXX
  99%    XXX
 100%    XXX (longest request)
```

**Success Criteria**:
- ✓ Failed requests: 0
- ✓ 95th percentile: < 500ms
- ✓ No errors in server logs

---

### Option 2: wrk (Recommended)

**Installation**:
```bash
# Ubuntu/Debian
sudo apt-get install wrk

# macOS
brew install wrk

# Build from source (if not available)
git clone https://github.com/wg/wrk.git
cd wrk
make
sudo cp wrk /usr/local/bin/
```

**Basic Test - List Tasks**:
```bash
wrk -t4 -c100 -d30s http://localhost:8000/api/testuser/tasks
```

**Parameters**:
- `-t4`: 4 threads
- `-c100`: 100 concurrent connections
- `-d30s`: Duration of 30 seconds

**Expected Output**:
```
Running 30s test @ http://localhost:8000/api/testuser/tasks
  4 threads and 100 connections
  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency    XX.XXms   XX.XXms   XXX.XXms   XX.XX%
    Req/Sec     XXX.XX     XX.XX     XXX     XX.XX%
  XXXXX requests in 30.XXs, XX.XXMB read
Requests/sec:   XXXX.XX
Transfer/sec:      X.XXMB
```

**Success Criteria**:
- ✓ Average latency: < 200ms
- ✓ Max latency: < 500ms
- ✓ No read/write errors
- ✓ Requests/sec: > 200

**Advanced Test with Lua Script**:
```lua
-- post_task.lua
wrk.method = "POST"
wrk.body   = '{"title": "Performance test task", "description": "Load testing"}'
wrk.headers["Content-Type"] = "application/json"
```

```bash
wrk -t4 -c100 -d30s -s post_task.lua http://localhost:8000/api/testuser/tasks
```

---

### Option 3: Locust (Python-based)

**Installation**:
```bash
pip install locust
```

**Create Test File** (`locustfile.py`):
```python
from locust import HttpUser, task, between
import random

class TaskAPIUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests

    def on_start(self):
        """Create initial test data"""
        self.user_id = f"testuser_{random.randint(1, 100)}"
        self.task_ids = []

        # Create 5 tasks for this user
        for i in range(5):
            response = self.client.post(
                f"/api/{self.user_id}/tasks",
                json={
                    "title": f"Task {i}",
                    "description": f"Test task {i}"
                }
            )
            if response.status_code == 201:
                self.task_ids.append(response.json()["id"])

    @task(3)
    def list_tasks(self):
        """List all tasks (most common operation)"""
        self.client.get(f"/api/{self.user_id}/tasks")

    @task(2)
    def get_task(self):
        """Get a single task"""
        if self.task_ids:
            task_id = random.choice(self.task_ids)
            self.client.get(f"/api/{self.user_id}/tasks/{task_id}")

    @task(1)
    def create_task(self):
        """Create a new task"""
        response = self.client.post(
            f"/api/{self.user_id}/tasks",
            json={
                "title": f"New task {random.randint(1, 1000)}",
                "description": "Performance test"
            }
        )
        if response.status_code == 201:
            self.task_ids.append(response.json()["id"])

    @task(1)
    def update_task(self):
        """Update a task"""
        if self.task_ids:
            task_id = random.choice(self.task_ids)
            self.client.put(
                f"/api/{self.user_id}/tasks/{task_id}",
                json={
                    "title": f"Updated task {random.randint(1, 1000)}"
                }
            )

    @task(1)
    def toggle_completion(self):
        """Toggle task completion"""
        if self.task_ids:
            task_id = random.choice(self.task_ids)
            self.client.patch(
                f"/api/{self.user_id}/tasks/{task_id}/complete",
                json={"completed": random.choice([True, False])}
            )
```

**Run Locust**:
```bash
# Start Locust web interface
locust -f locustfile.py --host=http://localhost:8000

# Or run headless mode
locust -f locustfile.py --host=http://localhost:8000 \
  --users 100 --spawn-rate 10 --run-time 60s --headless
```

**Web Interface**: Open http://localhost:8089
- Set users: 100
- Spawn rate: 10 users/second
- Host: http://localhost:8000

**Success Criteria**:
- ✓ 0% failure rate
- ✓ 95th percentile response time: < 500ms
- ✓ Average response time: < 200ms
- ✓ Requests/sec: > 200

---

## Test Scenarios

### Scenario 1: Read-Heavy Load (Typical Usage)
**Profile**: 70% reads, 20% writes, 10% updates/deletes

```bash
# Using wrk with Lua script
cat > read_heavy.lua << 'EOF'
request = function()
  local rand = math.random(1, 10)
  if rand <= 7 then
    -- 70% - List tasks
    return wrk.format("GET", "/api/testuser/tasks")
  elseif rand <= 9 then
    -- 20% - Create task
    wrk.method = "POST"
    wrk.body = '{"title": "Test task", "description": "Load test"}'
    wrk.headers["Content-Type"] = "application/json"
    return wrk.format("POST", "/api/testuser/tasks")
  else
    -- 10% - Get single task
    return wrk.format("GET", "/api/testuser/tasks/1")
  end
end
EOF

wrk -t4 -c100 -d60s -s read_heavy.lua http://localhost:8000
```

**Expected Results**:
- Average latency: < 150ms
- 95th percentile: < 400ms
- Throughput: > 300 req/sec

---

### Scenario 2: Write-Heavy Load (Bulk Import)
**Profile**: 80% writes, 20% reads

```bash
# Using Apache Bench for POST requests
ab -n 1000 -c 100 -p task_data.json -T application/json \
  http://localhost:8000/api/testuser/tasks
```

**task_data.json**:
```json
{"title": "Bulk import task", "description": "Performance test"}
```

**Expected Results**:
- Average latency: < 250ms
- 95th percentile: < 500ms
- Throughput: > 150 req/sec
- No database connection errors

---

### Scenario 3: Mixed Operations (Realistic)
**Profile**: Balanced mix of all operations

Use Locust script above with default task weights.

**Expected Results**:
- Average latency: < 200ms
- 95th percentile: < 500ms
- Throughput: > 200 req/sec
- 0% failure rate

---

### Scenario 4: Spike Test (Sudden Load)
**Profile**: Rapid increase from 0 to 100 concurrent users

```bash
# Using Locust
locust -f locustfile.py --host=http://localhost:8000 \
  --users 100 --spawn-rate 50 --run-time 30s --headless
```

**Expected Results**:
- System handles spike without errors
- Response times stabilize within 5 seconds
- No connection pool exhaustion
- No database timeout errors

---

### Scenario 5: Sustained Load (Endurance)
**Profile**: 50 concurrent users for 5 minutes

```bash
wrk -t4 -c50 -d300s http://localhost:8000/api/testuser/tasks
```

**Expected Results**:
- Consistent performance throughout test
- No memory leaks (check server memory usage)
- No connection pool issues
- Response times remain stable

---

## Monitoring During Tests

### 1. Server Logs
Monitor server logs for errors:
```bash
# In server terminal, watch for:
# - ERROR messages
# - Database connection errors
# - Timeout errors
# - Stack traces
```

### 2. Database Connections
Check connection pool usage:
```python
# Add to main.py for monitoring
from backend.src.database.connection import engine

@app.get("/metrics")
async def metrics():
    pool = engine.pool
    return {
        "pool_size": pool.size(),
        "checked_in": pool.checkedin(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow()
    }
```

**Monitor**: `curl http://localhost:8000/metrics`

**Expected**:
- checked_out: < pool_size + max_overflow
- No overflow warnings in logs

### 3. System Resources
Monitor system resources during test:
```bash
# CPU and Memory
top -p $(pgrep -f uvicorn)

# Or use htop
htop -p $(pgrep -f uvicorn)
```

**Expected**:
- CPU: < 80% per core
- Memory: Stable (no continuous growth)

---

## Performance Benchmarks

### Target Metrics (T030 Requirements)

| Metric | Target | Acceptable | Fail |
|--------|--------|------------|------|
| Concurrent Users | 100 | 100 | < 100 |
| Average Response Time | < 200ms | < 300ms | > 500ms |
| 95th Percentile | < 400ms | < 500ms | > 500ms |
| Error Rate | 0% | < 0.1% | > 0.1% |
| Throughput | > 200 req/s | > 150 req/s | < 150 req/s |

### Endpoint-Specific Targets

| Endpoint | Avg Latency | 95th Percentile |
|----------|-------------|-----------------|
| GET /tasks | < 100ms | < 200ms |
| GET /tasks/{id} | < 50ms | < 100ms |
| POST /tasks | < 150ms | < 300ms |
| PUT /tasks/{id} | < 150ms | < 300ms |
| PATCH /tasks/{id}/complete | < 100ms | < 200ms |
| DELETE /tasks/{id} | < 100ms | < 200ms |

---

## Optimization Tips

### If Performance is Below Target:

1. **Database Optimization**:
   - Verify indexes are created: `\d tasks` in psql
   - Check query execution plans
   - Increase connection pool size if needed

2. **Server Configuration**:
   - Use multiple Uvicorn workers: `--workers 4`
   - Increase worker timeout if needed
   - Use Gunicorn with Uvicorn workers for production

3. **Database Connection**:
   - Increase pool_size and max_overflow
   - Reduce pool_pre_ping overhead (if network is stable)
   - Use connection pooling at database level (PgBouncer)

4. **Code Optimization**:
   - Add caching for frequently accessed data
   - Use async database operations (already implemented)
   - Optimize query patterns (select only needed columns)

---

## Test Report Template

```markdown
# Performance Test Report - T030

**Date**: _______________
**Tester**: _______________
**Environment**: Development/Staging/Production

## Test Configuration
- Tool: Apache Bench / wrk / Locust
- Concurrent Users: 100
- Duration: 60 seconds
- Total Requests: _______

## Results

### Overall Performance
- Average Response Time: _____ ms
- 95th Percentile: _____ ms
- Max Response Time: _____ ms
- Throughput: _____ req/sec
- Error Rate: _____ %

### Endpoint Breakdown
| Endpoint | Avg (ms) | 95th (ms) | Max (ms) | Errors |
|----------|----------|-----------|----------|--------|
| GET /tasks | | | | |
| GET /tasks/{id} | | | | |
| POST /tasks | | | | |
| PUT /tasks/{id} | | | | |
| PATCH /tasks/{id}/complete | | | | |
| DELETE /tasks/{id} | | | | |

### System Resources
- Peak CPU Usage: _____ %
- Peak Memory Usage: _____ MB
- Database Connections: _____ / _____

### Issues Encountered
- [ ] None
- [ ] High latency (> 500ms)
- [ ] Errors/failures
- [ ] Connection pool exhaustion
- [ ] Memory leaks
- [ ] Other: _______________

## Pass/Fail Criteria

- [ ] ✓ 100 concurrent users handled
- [ ] ✓ Average response time < 300ms
- [ ] ✓ 95th percentile < 500ms
- [ ] ✓ Error rate < 0.1%
- [ ] ✓ No server crashes
- [ ] ✓ No database errors

**Overall Result**: ☐ PASS  ☐ FAIL

## Recommendations
_______________________________________________
_______________________________________________

## Conclusion
_______________________________________________
_______________________________________________
```

---

## Completion Criteria

**T030 is complete when:**
- 100 concurrent requests handled successfully
- 95th percentile response time < 500ms
- Error rate = 0%
- No server or database errors
- Performance report completed

**Mark as complete in tasks.md:**
```markdown
- [x] T030 Performance test with 100 concurrent requests (verify <500ms response time, no errors)
```

---

## Quick Start Commands

```bash
# 1. Start server
uvicorn backend.src.api.main:app --host 0.0.0.0 --port 8000

# 2. Create test data
for i in {1..10}; do
  curl -X POST "http://localhost:8000/api/testuser/tasks" \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"Test task $i\"}"
done

# 3. Run performance test (choose one)

# Option A: Apache Bench
ab -n 1000 -c 100 http://localhost:8000/api/testuser/tasks

# Option B: wrk
wrk -t4 -c100 -d60s http://localhost:8000/api/testuser/tasks

# Option C: Locust
locust -f locustfile.py --host=http://localhost:8000 \
  --users 100 --spawn-rate 10 --run-time 60s --headless

# 4. Review results and complete report
```

---

**Testing Date**: _____________
**Tested By**: _____________
**Result**: ☐ PASS  ☐ FAIL
**Notes**: _____________
