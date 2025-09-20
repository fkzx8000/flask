#!/bin/bash

# Script to prepare project for Play with Docker deployment

echo "🚀 Preparing Cover Designer Project for Play with Docker"
echo "======================================================="

# Create deployment directory
mkdir -p deploy-pwd
cd deploy-pwd

# Copy essential files
echo "📂 Copying project files..."
cp ../app_simple.py ./app.py
cp ../requirements.txt ./
cp ../models.py ./
cp ../auth.py ./
cp ../meetings.py ./
cp ../customers.py ./
cp ../employees.py ./
cp ../appointments.py ./
cp ../schedules.py ./
cp ../notifications.py ./
cp ../appointment_types.py ./
cp ../calendar_integration.py ./
cp ../dashboard.py ./
cp ../realtime_events.py ./
cp ../assignments.py ./
cp ../settings.py ./
cp ../setup_data.py ./

# Create simplified docker-compose for PWD
cat > docker-compose.yml << 'EOF'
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
EOF

# Create Dockerfile for PWD
cat > Dockerfile << 'EOF'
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
EOF

# Create startup script
cat > start.sh << 'EOF'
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
EOF

chmod +x start.sh

# Create quick test script
cat > test-api.sh << 'EOF'
#!/bin/bash

echo "🧪 Testing API Endpoints"
echo "========================"

BASE_URL="http://localhost:5000"

echo "1. Health Check:"
curl -s "$BASE_URL/health" | jq . || curl -s "$BASE_URL/health"

echo -e "\n2. API Info:"
curl -s "$BASE_URL/" | jq . || curl -s "$BASE_URL/"

echo -e "\n3. Register Test User:"
curl -X POST "$BASE_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "test123",
    "role": "customer"
  }' | jq . || echo "Registration request sent"

echo -e "\n4. Login Test:"
TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123"
  }' | jq -r '.access_token' 2>/dev/null)

if [ "$TOKEN" != "null" ] && [ "$TOKEN" != "" ]; then
    echo "✅ Login successful! Token: ${TOKEN:0:20}..."

    echo -e "\n5. Get Appointment Types:"
    curl -s "$BASE_URL/appointment-types/" \
      -H "Authorization: Bearer $TOKEN" | jq . || echo "Request sent"
else
    echo "❌ Login failed"
fi

echo -e "\n\n🎉 Test completed!"
EOF

chmod +x test-api.sh

# Create README for PWD
cat > README-PWD.md << 'EOF'
# Cover Designer Scheduler - Play with Docker Demo

## Quick Start

1. **Start the system:**
   ```bash
   ./start.sh
   ```

2. **Test the API:**
   ```bash
   ./test-api.sh
   ```

3. **Access the applications:**
   - API: http://localhost:5000
   - pgAdmin: http://localhost:8080

## Available Commands

```bash
# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop everything
docker-compose down

# Restart
docker-compose restart

# Clean up
docker-compose down -v
```

## API Examples

### Register User
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "email": "demo@example.com",
    "password": "demo123",
    "role": "customer"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "password": "demo123"
  }'
```

### Health Check
```bash
curl http://localhost:5000/health
```

## Default Credentials
- **Admin User**: admin / admin123
- **pgAdmin**: admin@scheduler.com / admin123

## Features Included
✅ User Management & Authentication
✅ Appointment Booking System
✅ Employee Management
✅ Calendar Integration
✅ Notification System
✅ Dashboard & Analytics
✅ Real-time Updates Structure

Enjoy testing! 🚀
EOF

echo ""
echo "✅ Deployment package created in 'deploy-pwd' directory!"
echo ""
echo "📁 Contents:"
ls -la

echo ""
echo "🎯 Next steps:"
echo "1. Create archive: tar -czf scheduler-pwd.tar.gz *"
echo "2. Upload to Play with Docker"
echo "3. Extract and run: ./start.sh"
EOF