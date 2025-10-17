# WordPress Integration Guide

Complete guide to running the Persona Analysis System on your WordPress homepage.

## Architecture Overview

```
┌─────────────────┐        HTTP/REST API      ┌──────────────────┐
│                 │ ◄──────────────────────►  │                  │
│   WordPress     │                           │  Python Backend  │
│   (Frontend)    │   JSON requests/responses │  (Flask API)     │
│                 │                           │                  │
└─────────────────┘                           └──────────────────┘
        │                                              │
        │                                              │
        ▼                                              ▼
  User Interface                              Profile Generation
  Shortcodes/Blocks                          LLM Analysis
  AJAX Requests                              Clustering
                                             File Storage
```

**Components:**
1. **Python Flask API** (`api_server.py`) - Backend processing
2. **WordPress Plugin** - Frontend interface
3. **REST API** - Communication layer

## Installation

### Part 1: Set Up the Python API Server

#### 1. Install Dependencies

```bash
cd /path/to/personas
pip install flask flask-cors
# or
pip install -r requirements.txt
```

#### 2. Configure Environment

Ensure your `.env` file has API keys:

```bash
cp config/.env.example config/.env
# Edit config/.env with your OpenAI/Google API keys
```

#### 3. Test the API Server

```bash
# Start the server
python api_server.py

# In another terminal, test it
curl http://localhost:5000/api/health
```

You should see:
```json
{
  "status": "ok",
  "version": "1.0.0",
  "timestamp": "2025-10-17T..."
}
```

#### 4. Run API Server in Production

**Option A: Using systemd (Linux)**

Create `/etc/systemd/system/persona-api.service`:

```ini
[Unit]
Description=Persona Analysis API Server
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/personas
Environment="PATH=/path/to/personas/venv/bin"
ExecStart=/path/to/personas/venv/bin/python api_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable persona-api
sudo systemctl start persona-api
sudo systemctl status persona-api
```

**Option B: Using Gunicorn (Recommended for production)**

```bash
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 --timeout 300 api_server:app
```

**Option C: Using Docker**

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "api_server.py"]
```

Build and run:
```bash
docker build -t persona-api .
docker run -d -p 5000:5000 --env-file config/.env persona-api
```

### Part 2: Install WordPress Plugin

#### 1. Copy Plugin to WordPress

```bash
# Copy the plugin directory
cp -r wordpress-plugin/persona-analysis /path/to/wordpress/wp-content/plugins/
```

#### 2. Activate Plugin

1. Log into WordPress admin
2. Go to **Plugins** → **Installed Plugins**
3. Find **Persona Analysis System**
4. Click **Activate**

#### 3. Configure Plugin

1. Go to **Persona Analysis** → **Settings**
2. Set **API Server URL**: `http://localhost:5000/api`
   - If on different server: `http://your-server-ip:5000/api`
   - If using domain: `https://api.yourdomain.com/api`
3. Click **Test Connection** to verify
4. Save settings

## Usage on WordPress

### Method 1: Shortcode (Easiest)

Add this shortcode to any page or post:

```
[persona_generator]
```

This creates a full persona generation interface on your page.

**Preview:**
```
┌────────────────────────────────────┐
│   Generate User Personas           │
├────────────────────────────────────┤
│ Number of Profiles: [288]          │
│ ☑ Run LLM analysis                 │
│ ☑ Run clustering                   │
│                                    │
│ [Generate Personas] button         │
└────────────────────────────────────┘
```

### Method 2: Gutenberg Block (Advanced)

When editing a page:
1. Click **+** to add block
2. Search for "Persona Analysis"
3. Select the block
4. Configure options
5. Publish

### Method 3: PHP Template (For Developers)

In your theme's template:

```php
<?php echo do_shortcode('[persona_generator]'); ?>
```

## Available Shortcodes

### 1. Simple Generator

```
[persona_generator default_count="288"]
```

**Options:**
- `default_count` - Default number of profiles (default: 288)

### 2. Full Analysis Interface

```
[persona_analysis mode="full"]
```

**Options:**
- `mode` - Interface mode: `full`, `generate`, `analyze`, `cluster`

### 3. Display Results

```
[persona_results job_id="abc-123-def"]
```

**Options:**
- `job_id` - Job ID from previous generation (required)

## API Endpoints

The Flask server provides these endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/config` | GET | Get configuration |
| `/api/generate` | POST | Generate profiles |
| `/api/analyze` | POST | Analyze profiles |
| `/api/cluster` | POST | Cluster personas |
| `/api/pipeline` | POST | Run full pipeline |
| `/api/jobs/<id>` | GET | Check job status |
| `/api/download/<file>` | GET | Download result files |

### Example API Calls

**Generate profiles:**
```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"n_profiles": 288}'
```

**Run full pipeline:**
```bash
curl -X POST http://localhost:5000/api/pipeline \
  -H "Content-Type: application/json" \
  -d '{"limit_analysis": 10, "n_clusters": 6}'
```

**Check job status:**
```bash
curl http://localhost:5000/api/jobs/abc-123-def
```

## Security Configuration

### 1. Restrict API Access

Edit `api_server.py` to add authentication:

```python
from flask import request
from functools import wraps

API_KEY = os.getenv('API_SECRET_KEY')

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        key = request.headers.get('X-API-Key')
        if key != API_KEY:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Apply to endpoints
@app.route('/api/generate', methods=['POST'])
@require_api_key
def generate_profiles():
    # ...
```

Then update WordPress plugin to send API key in headers.

### 2. Use HTTPS

Always use HTTPS in production:
- Set up SSL certificate (Let's Encrypt)
- Use reverse proxy (Nginx/Apache)
- Update API URL to `https://`

### 3. Rate Limiting

Add rate limiting to prevent abuse:

```bash
pip install flask-limiter
```

```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=lambda: request.remote_addr,
    default_limits=["100 per day", "10 per hour"]
)

@app.route('/api/pipeline', methods=['POST'])
@limiter.limit("5 per hour")
def run_pipeline():
    # ...
```

## Deployment Scenarios

### Scenario 1: Same Server

WordPress and Python API on same server:

```
Server: your-domain.com
- WordPress: https://your-domain.com
- API: http://localhost:5000/api

WordPress connects to: http://localhost:5000/api
```

### Scenario 2: Separate Servers

WordPress and API on different servers:

```
Web Server: your-domain.com
- WordPress: https://your-domain.com

API Server: api-server.com
- API: http://api-server.com:5000/api

WordPress connects to: http://api-server.com:5000/api
```

**Important:** Ensure firewall allows connection.

### Scenario 3: Cloud Deployment

**API on AWS Lambda/Google Cloud Functions:**
- Package Python code as serverless function
- Set up API Gateway
- WordPress connects to gateway URL

**WordPress on shared hosting:**
- API must be on separate VPS/cloud server
- Use reverse proxy for clean URLs

## Troubleshooting

### Issue: "Connection failed" in WordPress

**Cause:** WordPress can't reach API server

**Solutions:**
1. Check API server is running: `curl http://localhost:5000/api/health`
2. Check firewall settings
3. Verify API URL in WordPress settings
4. Check CORS settings in `api_server.py`

### Issue: "Job failed" errors

**Cause:** API processing error

**Solutions:**
1. Check API server logs
2. Verify API keys in `.env`
3. Test API directly with curl
4. Check `logs/persona_analysis.log`

### Issue: Timeout errors

**Cause:** LLM analysis taking too long

**Solutions:**
1. Use `limit_analysis` parameter for testing
2. Increase PHP timeout in WordPress
3. Enable parallel processing in config
4. Use faster LLM model

### Issue: CORS errors in browser console

**Cause:** Cross-origin restrictions

**Solution:** Ensure `flask-cors` is installed and CORS is enabled:
```python
from flask_cors import CORS
CORS(app)
```

## Advanced Configuration

### Custom Styling

Override plugin CSS in your theme:

```css
/* In your theme's style.css */
.persona-analysis-generator .pa-card {
    background: #f9f9f9;
    border: 2px solid #0073aa;
}

.pa-btn-primary {
    background: #your-brand-color;
}
```

### Custom JavaScript

Add custom handling:

```javascript
// In your theme's JS
jQuery(document).on('persona_generation_complete', function(event, data) {
    console.log('Personas generated:', data);
    // Your custom logic
});
```

### Webhook Integration

Send results to external services:

```python
# In api_server.py
import requests

@app.route('/api/pipeline', methods=['POST'])
def run_pipeline():
    # ... existing code ...

    if job.status == "completed":
        # Send webhook
        requests.post('https://your-webhook-url.com', json=job.result)
```

## Performance Optimization

### 1. Enable Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/config', methods=['GET'])
@cache.cached(timeout=300)
def get_config():
    # ...
```

### 2. Background Processing

Use Celery for long-running tasks:

```bash
pip install celery redis
```

```python
from celery import Celery

celery = Celery('persona_api', broker='redis://localhost:6379')

@celery.task
def process_pipeline(data):
    # Run pipeline asynchronously
    pass
```

### 3. Database Storage

Store jobs in database instead of memory:

```bash
pip install sqlalchemy
```

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine('sqlite:///jobs.db')
# Store jobs in DB
```

## Monitoring

### Health Checks

Set up monitoring:

```bash
# Cron job to check API health
*/5 * * * * curl -f http://localhost:5000/api/health || systemctl restart persona-api
```

### Logging

Check logs:

```bash
# API logs
tail -f logs/persona_analysis.log

# System logs
journalctl -u persona-api -f
```

## Support & Resources

- **Plugin Settings**: WordPress Admin → Persona Analysis → Settings
- **Test Connection**: Use "Test API Connection" button in settings
- **API Documentation**: See main README.md
- **Examples**: Check `wordpress-plugin/` directory

## Next Steps

1. ✅ Install and configure plugin
2. ✅ Add shortcode to homepage
3. ✅ Test with limited profiles first
4. ✅ Review security settings
5. ✅ Set up monitoring
6. ✅ Deploy to production

---

**Questions?** Check the main README.md or open an issue on GitHub.
