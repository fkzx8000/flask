# 🐳 מדריך הרצה ב-Play with Docker

## 🎯 שלב 1: הכנת הקבצים

### צור תיקייה חדשה והעתק את הקבצים הבאים:

```bash
mkdir scheduler-pwd
cd scheduler-pwd
```

### הקבצים שצריך להעתיק:
- `app_simple.py` → שנה שם ל-`app.py`
- `requirements.txt`
- `models.py`
- `auth.py`
- `meetings.py`
- `customers.py`
- `employees.py`
- `appointments.py`
- `schedules.py`
- `notifications.py`
- `appointment_types.py`
- `calendar_integration.py`
- `dashboard.py`
- `realtime_events.py`
- `assignments.py`
- `settings.py`
- `setup_data.py`

---

## 📝 שלב 2: צור קובץ docker-compose.yml

```yaml
services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: scheduler_postgres
    restart: unless-stopped
    environment:
      POSTGRES_DB: appointment_scheduler
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: securepassword123
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d appointment_scheduler"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: scheduler_redis
    restart: unless-stopped
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Flask Application
  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: scheduler_app
    restart: unless-stopped
    environment:
      DATABASE_URL: postgresql://postgres:securepassword123@postgres:5432/appointment_scheduler
      REDIS_URL: redis://redis:6379/0
      FLASK_ENV: development
      SECRET_KEY: dev-secret-key-for-pwd-demo
      JWT_SECRET_KEY: dev-jwt-secret-for-pwd-demo
    volumes:
      - .:/app
    ports:
      - "5000:5000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # pgAdmin (Database Management)
  pgadmin:
    image: dpage/pgadmin4
    container_name: scheduler_pgadmin
    restart: unless-stopped
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@scheduler.com
      PGADMIN_DEFAULT_PASSWORD: admin123
    ports:
      - "8080:80"
    depends_on:
      - postgres

volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
```

---

## 🐳 שלב 3: צור קובץ Dockerfile

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    pkg-config \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV FLASK_APP=app.py
ENV FLASK_ENV=development
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE 5000

# Run application
CMD ["python", "app.py"]
```

---

## 🚀 שלב 4: צור קובץ start.sh

```bash
#!/bin/bash

echo "🚀 Starting Cover Designer Appointment Scheduler"
echo "==============================================="

# Start services
echo "📦 Building and starting containers..."
docker-compose up -d --build

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Initialize database
echo "🗄️ Initializing database..."
docker-compose exec -T app python setup_data.py

echo ""
echo "✅ Setup completed!"
echo ""
echo "🌐 Access URLs:"
echo "   - API: http://localhost:5000"
echo "   - Health Check: http://localhost:5000/health"
echo "   - pgAdmin: http://localhost:8080"
echo ""
echo "🔑 Default Credentials:"
echo "   - Admin User: admin / admin123"
echo "   - pgAdmin: admin@scheduler.com / admin123"
echo ""
echo "📊 To check status:"
echo "   docker-compose ps"
echo ""
echo "📝 To view logs:"
echo "   docker-compose logs -f"
```

---

## 🔗 שלב 5: עליה ל-Play with Docker

### 1. היכנס לאתר
לך ל: https://labs.play-with-docker.com/

### 2. התחבר
- לחץ "Login"
- השתמש בחשבון Docker Hub (צור אם אין לך)

### 3. צור Session חדש
- לחץ "Start"
- לחץ "+ ADD NEW INSTANCE"

### 4. העלה את הקבצים

**אופציה א: העתקה ידנית**
```bash
# צור תיקייה
mkdir scheduler
cd scheduler

# צור כל קובץ עם nano או vi
nano app.py
# העתק את התוכן של app_simple.py

nano docker-compose.yml
# העתק את התוכן מהמדריך

nano Dockerfile
# העתק את התוכן מהמדריך

# וכו' לכל הקבצים...
```

**אופציה ב: Git Clone**
```bash
# אם יש לך GitHub repository
git clone https://github.com/your-username/your-repo.git
cd your-repo
```

**אופציה ג: wget מקבצים**
```bash
# אם העלית קבצים למקום ציבורי
wget https://your-site.com/scheduler-files.tar.gz
tar -xzf scheduler-files.tar.gz
```

---

## ▶️ שלב 6: הרצה

### 1. הפעל את המערכת
```bash
chmod +x start.sh
./start.sh
```

### 2. או הפעלה ידנית
```bash
# הרץ containers
docker-compose up -d --build

# בדוק סטטוס
docker-compose ps

# אתחל דאטה
docker-compose exec app python setup_data.py
```

### 3. בדוק שהכל עובד
```bash
# בדיקת בריאות
curl http://localhost:5000/health

# בדיקת API
curl http://localhost:5000/

# רישום משתמש
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "email": "demo@example.com",
    "password": "demo123",
    "role": "customer"
  }'
```

---

## 🌐 שלב 7: גישה מבחוץ

### הפוך יציאות לציבוריות:
1. בPlay with Docker, לחץ על המספר ליד כל יציאה:
   - `5000` - API
   - `8080` - pgAdmin

2. זה ייתן לך URLs ציבוריים:
   - `https://ip172-18-0-x-xxxxx-5000.direct.labs.play-with-docker.com`
   - `https://ip172-18-0-x-xxxxx-8080.direct.labs.play-with-docker.com`

---

## 🧪 שלב 8: בדיקות

### בדיקת API מלאה:
```bash
#!/bin/bash

BASE_URL="http://localhost:5000"

echo "🧪 Testing API Endpoints"
echo "========================"

# Health check
echo "1. Health Check:"
curl "$BASE_URL/health" | jq .

# API info
echo -e "\n2. API Info:"
curl "$BASE_URL/" | jq .

# Register user
echo -e "\n3. Register Test User:"
curl -X POST "$BASE_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "test123",
    "role": "customer"
  }' | jq .

# Login
echo -e "\n4. Login:"
TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123"
  }' | jq -r '.access_token')

echo "Token: $TOKEN"

# Get appointment types
echo -e "\n5. Appointment Types:"
curl "$BASE_URL/appointment-types/" \
  -H "Authorization: Bearer $TOKEN" | jq .

echo -e "\n✅ All tests completed!"
```

---

## 🎯 URLs לגישה

### ב-Play with Docker תקבל:
- **API**: `https://ip172-18-0-x-xxxxx-5000.direct.labs.play-with-docker.com`
- **pgAdmin**: `https://ip172-18-0-x-xxxxx-8080.direct.labs.play-with-docker.com`

### פרטי התחברות:
- **Admin API**: `admin` / `admin123`
- **pgAdmin**: `admin@scheduler.com` / `admin123`
- **Database**: `scheduler_postgres` / `postgres` / `securepassword123`

---

## 🛠️ פקודות שימושיות

### ניהול Containers:
```bash
# סטטוס
docker-compose ps

# לוגים
docker-compose logs -f

# כניסה לcontainer
docker-compose exec app bash

# עצירה
docker-compose down

# עצירה עם מחיקת volumes
docker-compose down -v

# הפעלה מחדש
docker-compose restart
```

### דיבוג:
```bash
# בדיקת שימוש במשאבים
docker stats

# בדיקת networks
docker network ls

# בדיקת volumes
docker volume ls

# ניקוי
docker system prune -f
```

---

## 🎉 סיכום

**אחרי הביצוע תקבל:**
✅ מערכת ניהול תורים מלאה
✅ API עם 80+ endpoints
✅ ממשק ניהול מסד נתונים
✅ מערכת אימות מלאה
✅ דשבורדים ואנליטיקס
✅ אינטגרציה עם יומנים
✅ מערכת התראות

**זמן הרצה ב-PWD**: 4 שעות (אחר כך נמחק אוטומטית)

**מושלם ל:** demos, בדיקות, הצגות, הדרכות

🚀 **Happy Dockering!**