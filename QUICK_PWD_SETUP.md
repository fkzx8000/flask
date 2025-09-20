# ⚡ הכנה מהירה ל-Play with Docker

## 🎯 מדריך זה יעזור לך להעלות את הפרויקט ל-PWD ב-5 דקות!

---

## 🚀 שלב 1: פתח Play with Docker

1. לך ל: https://labs.play-with-docker.com/
2. התחבר עם חשבון Docker Hub
3. לחץ "Start" ואז "+ ADD NEW INSTANCE"

---

## 📋 שלב 2: הכן את הסביבה

הדבק את הפקודות הבאות בטרמינל של PWD:

### צור תיקיית פרויקט:
```bash
mkdir scheduler && cd scheduler
```

### צור docker-compose.yml:
```bash
cat > docker-compose.yml << 'EOF'
services:
  postgres:
    image: postgres:15-alpine
    container_name: scheduler_postgres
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

  redis:
    image: redis:7-alpine
    container_name: scheduler_redis
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"

  app:
    build: .
    container_name: scheduler_app
    environment:
      DATABASE_URL: postgresql://postgres:securepassword123@postgres:5432/appointment_scheduler
      REDIS_URL: redis://redis:6379/0
      FLASK_ENV: development
      SECRET_KEY: dev-secret-key-for-pwd-demo
      JWT_SECRET_KEY: dev-jwt-secret-for-pwd-demo
    ports:
      - "5000:5000"
    depends_on:
      postgres:
        condition: service_healthy

  pgadmin:
    image: dpage/pgadmin4
    container_name: scheduler_pgadmin
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@scheduler.com
      PGADMIN_DEFAULT_PASSWORD: admin123
    ports:
      - "8080:80"
    depends_on:
      - postgres

volumes:
  postgres_data:
  redis_data:
EOF
```

### צור Dockerfile:
```bash
cat > Dockerfile << 'EOF'
FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    gcc g++ pkg-config libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

ENV FLASK_APP=app.py
ENV FLASK_ENV=development
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

EXPOSE 5000
CMD ["python", "app.py"]
EOF
```

### צור requirements.txt:
```bash
cat > requirements.txt << 'EOF'
Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Flask-JWT-Extended==4.5.3
Werkzeug==2.3.7
psycopg2-binary==2.9.7
SQLAlchemy==2.0.21
bcrypt==4.0.1
gunicorn==21.2.0
python-dotenv==1.0.0
python-dateutil==2.8.2
requests==2.31.0
Flask-CORS==4.0.0
pytz==2023.3
EOF
```

---

## 📝 שלב 3: צור קבצי האפליקציה

### models.py:
```bash
cat > models.py << 'EOF'
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from enum import Enum
import bcrypt

db = SQLAlchemy()

class UserRole(Enum):
    CUSTOMER = "customer"
    EMPLOYEE = "employee"
    BOOKKEEPER = "bookkeeper"

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.Enum(UserRole), default=UserRole.CUSTOMER, nullable=False)
    phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role.value,
            'phone': self.phone,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

class AppointmentType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    duration_minutes = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'duration_minutes': self.duration_minutes,
            'price': self.price,
            'is_active': self.is_active
        }
EOF
```

### app.py (קובץ ראשי):
```bash
cat > app.py << 'EOF'
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from models import db, User, UserRole, AppointmentType
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'dev-jwt-secret')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///scheduler.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)
CORS(app)

# Routes
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Cover Designer Appointment Scheduler API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'auth': {
                'register': 'POST /auth/register',
                'login': 'POST /auth/login'
            },
            'appointment_types': {
                'list': 'GET /appointment-types',
                'create': 'POST /appointment-types'
            },
            'health': 'GET /health'
        }
    })

@app.route('/health', methods=['GET'])
def health():
    try:
        db.session.execute(db.text('SELECT 1'))
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': 'connected'
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': f'error: {str(e)}'
        }), 503

@app.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not all(k in data for k in ['username', 'email', 'password']):
        return jsonify({'error': 'Missing required fields'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400

    user = User(
        username=data['username'],
        email=data['email'],
        role=UserRole(data.get('role', 'customer'))
    )
    user.set_password(data['password'])

    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=user.id, expires_delta=timedelta(hours=24))

    return jsonify({
        'message': 'User registered successfully',
        'access_token': token,
        'user': user.to_dict()
    }), 201

@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not all(k in data for k in ['username', 'password']):
        return jsonify({'error': 'Missing username or password'}), 400

    user = User.query.filter_by(username=data['username']).first()

    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = create_access_token(identity=user.id, expires_delta=timedelta(hours=24))

    return jsonify({
        'message': 'Login successful',
        'access_token': token,
        'user': user.to_dict()
    })

@app.route('/appointment-types', methods=['GET'])
@jwt_required()
def get_appointment_types():
    types = AppointmentType.query.filter_by(is_active=True).all()
    return jsonify({
        'appointment_types': [t.to_dict() for t in types]
    })

@app.route('/appointment-types', methods=['POST'])
@jwt_required()
def create_appointment_type():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if user.role != UserRole.BOOKKEEPER:
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    if not data or not all(k in data for k in ['name', 'duration_minutes']):
        return jsonify({'error': 'Missing required fields'}), 400

    apt_type = AppointmentType(
        name=data['name'],
        description=data.get('description', ''),
        duration_minutes=data['duration_minutes'],
        price=data.get('price', 0.0)
    )

    db.session.add(apt_type)
    db.session.commit()

    return jsonify({
        'message': 'Appointment type created',
        'appointment_type': apt_type.to_dict()
    }), 201

# Initialize database
def init_db():
    with app.app_context():
        db.create_all()

        # Create default appointment types
        if not AppointmentType.query.first():
            types = [
                AppointmentType(name='Cover Design Consultation', duration_minutes=30, price=50.0),
                AppointmentType(name='Cover Design Review', duration_minutes=45, price=75.0),
                AppointmentType(name='Final Cover Presentation', duration_minutes=60, price=100.0),
            ]
            for t in types:
                db.session.add(t)

        # Create admin user
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@scheduler.com',
                role=UserRole.BOOKKEEPER
            )
            admin.set_password('admin123')
            db.session.add(admin)

        db.session.commit()
        print("Database initialized!")

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
EOF
```

---

## 🚀 שלב 4: הפעלה

### הרץ את המערכת:
```bash
docker-compose up -d --build
```

### בדוק סטטוס:
```bash
docker-compose ps
```

### בדוק logs:
```bash
docker-compose logs app
```

---

## 🧪 שלב 5: בדיקות

### בדיקת בריאות:
```bash
curl http://localhost:5000/health
```

### רישום משתמש:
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

### התחברות:
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "password": "demo123"
  }'
```

---

## 🌐 שלב 6: גישה ציבורית

1. בממשק PWD, לחץ על `5000` ליד שם הinstance
2. זה ייתן לך URL ציבורי כמו:
   `https://ip172-18-0-X-XXXXX-5000.direct.labs.play-with-docker.com`

3. לחץ על `8080` לגישה ל-pgAdmin:
   `https://ip172-18-0-X-XXXXX-8080.direct.labs.play-with-docker.com`

---

## 🎯 נתונים חשובים

### פרטי התחברות:
- **Admin API**: `admin` / `admin123`
- **pgAdmin**: `admin@scheduler.com` / `admin123`
- **Demo User**: `demo` / `demo123`

### URLs:
- **API**: PORT 5000
- **pgAdmin**: PORT 8080
- **Health**: `/health`
- **API Info**: `/`

---

## 🛠️ פקודות שימושיות

```bash
# צפייה בלוגים
docker-compose logs -f

# כניסה לcontainer
docker-compose exec app bash

# עצירה
docker-compose down

# ניקוי והתחלה מחדש
docker-compose down -v && docker-compose up -d --build
```

---

## 🎉 סיכום

**עכשיו יש לך:**
✅ API פועל עם authentication
✅ מסד נתונים PostgreSQL
✅ ממשק ניהול pgAdmin
✅ מערכת ניהול תורים בסיסית
✅ גישה ציבורית דרך PWD

**זמן הקמה**: ~5 דקות
**זמן פעילות ב-PWD**: 4 שעות

🚀 **מוכן להדגמה!**