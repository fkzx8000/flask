# 📅 Cover Designer Appointment Scheduler

מערכת ניהול תורים מתקדמת למעצבי עטיפות - API מלא עם Docker לפרודקשן

## 🌟 תכונות עיקריות

### ✨ לקוחות (Customers)
- **הזמנת תורים**: בחירה מסוגי תורים שונים עם משכים שונים
- **אינטגרציה עם יומנים**: Google Calendar, Outlook, iCal
- **התראות בזמן אמת**: הודעות Push על עדכוני תורים
- **היסטוריית תורים**: צפייה בתורים עבר ועתיד
- **ניהול פרופיל**: עדכון פרטים אישיים והעדפות

### 👨‍💼 עובדים (Employees)
- **לוח זמנים אישי**: צפייה בתורים המוקצים
- **התראות עדכונים**: הודעות על שינויים בלוח הזמנים
- **ניהול זמינות**: עדכון שעות עבודה והפסקות

### 📊 מנהל/בוקקיפר (Bookkeeper)
- **דשבורד מתקדם**: סטטיסטיקות ואנליטיקה בזמן אמת
- **ניהול סוגי תורים**: הוספה, עריכה ומחיקה של סוגי שירותים
- **ניהול זמינות**: קביעת ימי עבודה וחופשות לעובדים
- **מרכז התראות**: שליחת עדכונים ללקוחות
- **ניהול עובדים**: הוספה והסרה של עובדים
- **הקצאת תורים**: הקצאה חכמה של תורים לעובדים
- **אנליטיקס הכנסות**: מעקב אחר הכנסות ומגמות

## 🚀 התחלה מהירה

### דרישות מערכת
```bash
- Docker & Docker Compose
- Git
- 4GB RAM מינימום
- 10GB שטח דיסק
```

### הגדרה ב-3 שלבים

#### 1. שכפול הפרויקט
```bash
git clone <repository-url>
cd flask
```

#### 2. הרצת סקריפט ההתחלה
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

#### 3. בחירת סביבת עבודה
- **פיתוח**: סביבה עם כלי ניהול מסד נתונים
- **פרודקשן**: סביבה מלאה עם HTTPS ומוניטורינג

## 🔧 סביבת פיתוח

### התחלה
```bash
# התחלת כל השירותים
docker-compose -f docker-compose.dev.yml up -d

# צפייה בלוגים
docker-compose -f docker-compose.dev.yml logs -f app_dev
```

### כתובות גישה
- **API**: http://localhost:5001
- **pgAdmin**: http://localhost:5050 (admin@coverdesigner.com / admin123)
- **Redis Commander**: http://localhost:8081

### עצירת סביבת פיתוח
```bash
docker-compose -f docker-compose.dev.yml down
```

## 🏭 סביבת פרודקשן

### הכנות לפרודקשן

#### 1. עדכון משתני סביבה
```bash
cp .env.example .env
nano .env
```

**משתנים חשובים לעדכן:**
```bash
# סיסמאות חזקות
POSTGRES_PASSWORD=your_strong_password
REDIS_PASSWORD=your_redis_password
SECRET_KEY=your_32_char_secret_key
JWT_SECRET_KEY=your_32_char_jwt_key

# הגדרות דומיין
APP_URL=https://scheduler.yourcompany.com

# הגדרות אימייל
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

#### 2. הגדרת תעודות SSL
```bash
# להטיל תעודות Let's Encrypt
mkdir -p nginx/ssl
# העתק את התעודות לתיקייה
cp /path/to/your/cert.pem nginx/ssl/
cp /path/to/your/key.pem nginx/ssl/
```

#### 3. הפעלת המערכת
```bash
# הפעלה
docker-compose -f docker-compose.prod.yml up -d

# בדיקת סטטוס
docker-compose -f docker-compose.prod.yml ps

# צפייה בלוגים
docker-compose -f docker-compose.prod.yml logs -f
```

### כתובות גישה בפרודקשן
- **API**: https://your-domain.com
- **Grafana**: http://your-server:3000 (admin / סיסמה מ-.env)
- **Prometheus**: http://your-server:9090

## 📊 מוניטורינג ואנליטיקס

### Grafana Dashboards
המערכת כוללת דשבורדים מוכנים:
- **Application Metrics**: ביצועי האפליקציה
- **Database Metrics**: ביצועי מסד הנתונים
- **System Metrics**: ביצועי המערכת

### בדיקות בריאות המערכת
```bash
# בדיקת בריאות כללית
curl http://localhost:5000/health

# בדיקת מוכנות
curl http://localhost:5000/ready

# בדיקת חיות
curl http://localhost:5000/live
```

## 💾 גיבויים

### גיבוי ידני
```bash
# יצירת גיבוי
docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U postgres appointment_scheduler > backup_$(date +%Y%m%d).sql

# שחזור מגיבוי
docker-compose -f docker-compose.prod.yml exec -T postgres psql -U postgres appointment_scheduler < backup_file.sql
```

### גיבוי אוטומטי
המערכת מגיבה אוטומטית מדי יום ב-2:00 לילה.
הגיבויים נשמרים ב-`./backups/`

## 🔐 אבטחה

### הגדרות אבטחה מומלצות

1. **עדכון סיסמאות ברירת מחדל**
```bash
# משתמש admin ראשוני
Username: admin
Password: admin123
# עדכן מיד לאחר התחלה!
```

2. **הגדרת Firewall**
```bash
# פתח רק יציאות נדרשות
ufw allow 80    # HTTP
ufw allow 443   # HTTPS
ufw allow 22    # SSH
```

3. **עדכונים שוטפים**
```bash
# עדכון images של Docker
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```

## 📱 API Reference

### נקודות קצה עיקריות

#### אימות (Authentication)
```bash
# רישום משתמש חדש
POST /auth/register
{
  "username": "user123",
  "email": "user@example.com",
  "password": "securepassword",
  "role": "customer"
}

# התחברות
POST /auth/login
{
  "username": "user123",
  "password": "securepassword"
}
```

#### הזמנת תורים
```bash
# רשימת סוגי תורים זמינים
GET /appointment-types/

# הזמנת תור חדש
POST /appointments/
{
  "employee_id": 1,
  "appointment_type_id": 2,
  "start_time": "2024-01-15T10:00:00",
  "customer_notes": "הערות מיוחדות"
}

# קבלת חריצים זמינים
GET /schedules/available-slots?date=2024-01-15&appointment_type_id=1
```

#### ניהול לוח זמנים
```bash
# הגדרת לוח זמנים לעובד
POST /schedules/employee/1
{
  "date": "2024-01-15",
  "start_time": "09:00",
  "end_time": "17:00",
  "is_available": true
}

# הגדרת מספר ימים בבת אחת
POST /schedules/employee/1/bulk
{
  "start_date": "2024-01-15",
  "end_date": "2024-01-21",
  "working_days": [0, 1, 2, 3, 4],
  "start_time": "09:00",
  "end_time": "17:00"
}
```

### דשבורדים
```bash
# דשבורד לקוח
GET /dashboard/customer

# דשבורד עובד
GET /dashboard/employee

# דשבורד מנהל
GET /dashboard/bookkeeper

# אנליטיקס הכנסות
GET /dashboard/analytics/revenue?period=month
```

## 🛠️ פתרון בעיות נפוצות

### מסד הנתונים לא מתחבר
```bash
# בדיקת סטטוס השירותים
docker-compose -f docker-compose.prod.yml ps

# הפעלה מחדש של מסד הנתונים
docker-compose -f docker-compose.prod.yml restart postgres

# צפייה בלוגי שגיאות
docker-compose -f docker-compose.prod.yml logs postgres
```

### שגיאות SSL
```bash
# בדיקת תעודות
openssl x509 -in nginx/ssl/cert.pem -text -noout

# יצירת תעודות self-signed לבדיקה
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem \
  -out nginx/ssl/cert.pem
```

### בעיות ביצועים
```bash
# בדיקת שימוש במשאבים
docker stats

# ניקוי volumes ישנים
docker volume prune

# ניקוי images לא בשימוש
docker image prune -a
```

## 📈 טיפטוי לביצועים

### הטבת ביצועים

1. **Redis Caching**
   - מפעיל cache אוטומטי לשאילתות נפוצות
   - TTL מוגדר ל-1 שעה לנתונים סטטיים

2. **Database Optimization**
   - Connection pooling
   - Query optimization
   - Index על עמודות חשובות

3. **Nginx Optimization**
   - Gzip compression
   - Static file caching
   - Rate limiting

### סקיילינג
```bash
# הוספת workers לאפליקציה
# ערוך docker-compose.prod.yml:
deploy:
  replicas: 3

# הפעלה מחדש
docker-compose -f docker-compose.prod.yml up -d --scale app=3
```

## 🔄 עדכונים ותחזוקה

### עדכון האפליקציה
```bash
# גיבוי לפני עדכון
./scripts/backup.sh

# משיכת גרסה חדשה
git pull origin main

# עדכון containers
docker-compose -f docker-compose.prod.yml build --no-cache
docker-compose -f docker-compose.prod.yml up -d
```

### תחזוקה שוטפת
```bash
# ניקוי לוגים ישנים
find logs/ -name "*.log*" -mtime +30 -delete

# ניקוי גיבויים ישנים
find backups/ -name "*.sql.gz" -mtime +30 -delete

# עדכון מסד הנתונים
docker-compose -f docker-compose.prod.yml exec app python -c "
from app import app, db
with app.app_context():
    db.create_all()
"
```

## 🎯 שילוב עם אפליקציית מובייל

### Flutter Integration
המערכת מוכנה לשילוב עם אפליקציית Flutter:

```dart
// דוגמת שימוש ב-Flutter
class ApiService {
  static const String baseUrl = 'https://scheduler.yourcompany.com';

  Future<List<AppointmentType>> getAppointmentTypes() async {
    final response = await http.get(
      Uri.parse('$baseUrl/appointment-types/'),
      headers: {'Authorization': 'Bearer $token'}
    );
    return AppointmentType.fromJsonList(response.body);
  }

  Future<Appointment> bookAppointment(BookingRequest request) async {
    final response = await http.post(
      Uri.parse('$baseUrl/appointments/'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json'
      },
      body: json.encode(request.toJson())
    );
    return Appointment.fromJson(response.body);
  }
}
```

### WebSocket Integration (עתידי)
```dart
// חיבור לעדכונים בזמן אמת
final socket = io.io('wss://scheduler.yourcompany.com', {
  'auth': {'token': authToken}
});

socket.on('appointment_updated', (data) {
  // עדכון UI בזמן אמת
  updateAppointmentInUI(data);
});
```

## 📞 תמיכה ועזרה

### מידע נוסף
- **לוגים**: `./logs/appointment_scheduler.log`
- **גיבויים**: `./backups/`
- **תצורת nginx**: `./nginx/conf.d/app.conf`

### דיבוג בעיות
```bash
# הפעלה במצב debug
FLASK_DEBUG=1 docker-compose -f docker-compose.dev.yml up

# בדיקת קונפיגורציה
docker-compose -f docker-compose.prod.yml config

# כניסה לcontainer לדיבוג
docker-compose -f docker-compose.prod.yml exec app bash
```

### משאבים נוספים
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Docker Compose Reference](https://docs.docker.com/compose/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Nginx Configuration](https://nginx.org/en/docs/)

---

## 📄 רישיון

MIT License - ראה קובץ LICENSE לפרטים נוספים.

## 👥 תרומה לפרויקט

נשמח לקבל תרומות! אנא:
1. צור Fork של הפרויקט
2. צור branch חדש לתכונה
3. בצע commit לשינויים
4. דחף ל-branch
5. פתח Pull Request

---

**הערה חשובה**: זכור לעדכן סיסמאות ברירת מחדל ולהגדיר תעודות SSL בפרודקשן! 🔒