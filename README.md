# 🩺 Container Doctor: AI-powered DevOps Agent

This project is an AI-powered agent that monitors your Docker containers in real-time, diagnoses errors using **Gemma 3**, and provides automated fixes or detailed Slack alerts.

---

## 🛠️ Step 1: Prerequisites & Dependencies
Before starting, ensure you have **Docker** and **Docker Compose** installed on your system.

### 1.1 Create the Project Structure
```bash
mkdir container-doctor && cd container-doctor
mkdir api
```

### 1.2 Define Requirements (`requirements.txt`)
Ensure your `requirements.txt` includes:
```text
docker==7.0.0
google-generativeai==0.8.3
python-dotenv==1.0.1
flask==3.0.3
requests==2.32.3
```

---

## ⚙️ Step 2: Environment Configuration (`.env`)
The `.env` file is where you store your API keys and monitoring settings. Create it in the root directory:

```bash
# Gemini AI Configuration
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemma-3-27b-it

# Monitoring Settings
TARGET_CONTAINERS=web,api,db
CHECK_INTERVAL=30
LOG_LINES=50
AUTO_FIX=true
MAX_DIAGNOSES_PER_HOUR=20

# Notifications (Optional)
SLACK_WEBHOOK_URL=your_webhook_url_here
```
> [!IMPORTANT]
> This project is optimized for **`gemma-3-27b-it`** to ensure stable quota and high-quality DevOps reasoning.

---

## 🐍 Step 3: The Doctor Script (`container_doctor.py`)
the `container_doctor.py` script contains the core monitoring and AI logic.

### Key Logic: The "Smart" Deduplication
To prevent API quota exhaustion, we implemented a **Timestamp Filter**:

```python
# Strip timestamps before hashing the error
clean_line = re.sub(r'(\d{4}[-/]\d{2}[-/]\d{2})|(\d{2}:?\d{2}:?\d{2})', '', line)
```
This ensures that if the *same* error repeats at different times, the doctor only diagnoses it **once**.

---

## 🐳 Step 4: Dockerizing the System
The agent runs in its own container with the Docker socket mounted for full visibility.

### 4.1 Create the `Dockerfile`
```dockerfile
FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY container_doctor.py .
EXPOSE 8080
CMD ["python", "-u", "container_doctor.py"]
```

### 4.2 Create `docker-compose.yaml`
Ensure the `container_doctor` service has the Docker socket volume mount:
```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```

---

## 🚀 Step 5: Deployment & Running
1. **Build and start the services**:
   ```bash
   sudo docker compose up --build -d
   ```
2. **Verify the doctor is healthy**:
   Check [http://localhost:8080/health](http://localhost:8080/health). You should see `"ai_ready": true`.

---

## ❌ Step 6: Troubleshooting (Common AI Errors)
If you encounter errors during setup:

### 404: Model Not Found
- **Fix**: Use the specific model list script or the provided **`gemma-3-27b-it`** model name.

### 429: Quota Exceeded
- **Fix**: Lower the `CHECK_INTERVAL` to 30s and verify the **Deduplication Logic** is active.

---

## ✅ Step 7: Testing the AI
Inject a fake error to see the doctor in action:
```bash
sudo docker exec web /bin/sh -c "echo 'ERROR: Database connection failed' > /proc/1/fd/2"
```
Wait 30 seconds, then visit **[http://localhost:8080/history](http://localhost:8080/history)** to see your AI diagnosis!
