# 📚 API Usage Examples

## Authentication Examples

### Register a New Customer
```bash
curl -X POST "http://localhost:5000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sarah_customer",
    "email": "sarah@example.com",
    "password": "securepass123",
    "phone": "+972-50-1234567",
    "role": "customer"
  }'
```

### Register a New Employee
```bash
curl -X POST "http://localhost:5000/employees/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_BOOKKEEPER_TOKEN" \
  -d '{
    "username": "emma_designer",
    "email": "emma@coverdesigner.com",
    "password": "employeepass123",
    "phone": "+972-50-9876543"
  }'
```

### Login
```bash
curl -X POST "http://localhost:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sarah_customer",
    "password": "securepass123"
  }'
```

## Appointment Management Examples

### Get Available Appointment Types
```bash
curl -X GET "http://localhost:5000/appointment-types/" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Get Available Time Slots
```bash
curl -X GET "http://localhost:5000/schedules/available-slots?date=2024-01-15&appointment_type_id=1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Book a New Appointment (Customer)
```bash
curl -X POST "http://localhost:5000/appointments/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer CUSTOMER_TOKEN" \
  -d '{
    "employee_id": 2,
    "appointment_type_id": 1,
    "start_time": "2024-01-15T10:00:00",
    "customer_notes": "I need help with a book cover design for a fantasy novel"
  }'
```

### Confirm an Appointment (Employee/Bookkeeper)
```bash
curl -X PATCH "http://localhost:5000/appointments/1/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer EMPLOYEE_TOKEN" \
  -d '{
    "status": "confirmed",
    "notes": "Looking forward to working on your fantasy cover!"
  }'
```

### Reschedule an Appointment (Bookkeeper)
```bash
curl -X PUT "http://localhost:5000/appointments/1" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "start_time": "2024-01-15T14:00:00"
  }'
```

## Schedule Management Examples

### Set Employee Working Hours
```bash
curl -X POST "http://localhost:5000/schedules/employee/2" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "date": "2024-01-15",
    "start_time": "09:00",
    "end_time": "17:00",
    "is_available": true,
    "notes": "Regular working day"
  }'
```

### Set Bulk Schedule (Week)
```bash
curl -X POST "http://localhost:5000/schedules/employee/2/bulk" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "start_date": "2024-01-15",
    "end_date": "2024-01-21",
    "working_days": [0, 1, 2, 3, 4],
    "start_time": "09:00",
    "end_time": "17:00",
    "is_available": true,
    "notes": "Regular work week"
  }'
```

### Mark Employee Unavailable (Day Off)
```bash
curl -X DELETE "http://localhost:5000/schedules/employee/2/date/2024-01-16" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "notes": "Personal day off"
  }'
```

## Notification Examples

### Send Custom Notification to Customer
```bash
curl -X POST "http://localhost:5000/notifications/send-custom" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "user_id": 1,
    "title": "New Weekend Slots Available!",
    "message": "We now offer weekend appointments. Book your Saturday slot today!",
    "notification_type": "promotion"
  }'
```

### Broadcast to All Customers
```bash
curl -X POST "http://localhost:5000/notifications/send" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "recipient_type": "all_customers",
    "title": "Holiday Schedule Update",
    "message": "Please note our modified hours during the holiday season.",
    "notification_type": "announcement"
  }'
```

### Get User Notifications
```bash
curl -X GET "http://localhost:5000/notifications/?is_read=false&limit=10" \
  -H "Authorization: Bearer USER_TOKEN"
```

### Mark Notification as Read
```bash
curl -X PATCH "http://localhost:5000/notifications/1/read" \
  -H "Authorization: Bearer USER_TOKEN"
```

## Dashboard and Analytics Examples

### Customer Dashboard
```bash
curl -X GET "http://localhost:5000/dashboard/customer" \
  -H "Authorization: Bearer CUSTOMER_TOKEN"
```

### Employee Dashboard
```bash
curl -X GET "http://localhost:5000/dashboard/employee" \
  -H "Authorization: Bearer EMPLOYEE_TOKEN"
```

### Bookkeeper Dashboard with Full Analytics
```bash
curl -X GET "http://localhost:5000/dashboard/bookkeeper" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN"
```

### Revenue Analytics
```bash
curl -X GET "http://localhost:5000/dashboard/analytics/revenue?period=month" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN"
```

### Booking Analytics
```bash
curl -X GET "http://localhost:5000/dashboard/analytics/bookings?period=week" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN"
```

## Calendar Integration Examples

### Download iCal for Appointment
```bash
curl -X GET "http://localhost:5000/calendar/appointment/1/ical" \
  -H "Authorization: Bearer USER_TOKEN" \
  --output appointment.ics
```

### Export User Calendar
```bash
curl -X GET "http://localhost:5000/calendar/user/calendar/export?start_date=2024-01-01&end_date=2024-01-31" \
  -H "Authorization: Bearer USER_TOKEN" \
  --output my_calendar.ics
```

### Get Google Calendar URL
```bash
curl -X GET "http://localhost:5000/calendar/google-calendar-url/1" \
  -H "Authorization: Bearer USER_TOKEN"
```

### Generate Calendar Feed Token
```bash
curl -X POST "http://localhost:5000/calendar/generate-calendar-token" \
  -H "Authorization: Bearer USER_TOKEN"
```

## Assignment Management Examples

### Assign Appointment to Employee
```bash
curl -X POST "http://localhost:5000/assignments/assign" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "appointment_id": 1,
    "employee_id": 2,
    "notes": "Emma is perfect for this fantasy cover project"
  }'
```

### Get Optimal Assignment Suggestion
```bash
curl -X POST "http://localhost:5000/assignments/optimal-assignment" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "appointment_id": 1
  }'
```

### Bulk Assign Multiple Appointments
```bash
curl -X POST "http://localhost:5000/assignments/bulk-assign" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "appointment_ids": [1, 2, 3],
    "employee_id": 2
  }'
```

### Get Employee Workload
```bash
curl -X GET "http://localhost:5000/assignments/employee/2/workload?start_date=2024-01-15&end_date=2024-01-21" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN"
```

## Settings Management Examples

### Get App Settings
```bash
curl -X GET "http://localhost:5000/settings/app" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN"
```

### Update Business Hours
```bash
curl -X PUT "http://localhost:5000/settings/app/business_hours" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "value": {
      "monday": {"start": "08:00", "end": "18:00", "enabled": true},
      "tuesday": {"start": "08:00", "end": "18:00", "enabled": true},
      "wednesday": {"start": "08:00", "end": "18:00", "enabled": true},
      "thursday": {"start": "08:00", "end": "18:00", "enabled": true},
      "friday": {"start": "08:00", "end": "16:00", "enabled": true},
      "saturday": {"start": "10:00", "end": "14:00", "enabled": true},
      "sunday": {"start": "10:00", "end": "14:00", "enabled": false}
    }
  }'
```

### Update User Preferences
```bash
curl -X POST "http://localhost:5000/settings/user/bulk" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer USER_TOKEN" \
  -d '{
    "settings": {
      "notifications": {
        "email_enabled": true,
        "push_enabled": true,
        "appointment_reminders": true
      },
      "preferences": {
        "timezone": "Asia/Jerusalem",
        "language": "he"
      }
    }
  }'
```

## Error Handling Examples

### Invalid Authentication
```bash
curl -X GET "http://localhost:5000/appointments/" \
  -H "Authorization: Bearer INVALID_TOKEN"

# Response:
{
  "msg": "Token has expired"
}
```

### Rate Limiting
```bash
# After exceeding rate limit:
{
  "error": "Rate limit exceeded",
  "message": "Too many requests"
}
```

### Validation Errors
```bash
curl -X POST "http://localhost:5000/appointments/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer CUSTOMER_TOKEN" \
  -d '{
    "employee_id": 999,
    "appointment_type_id": 1
  }'

# Response:
{
  "error": "Employee not found or inactive"
}
```

## Health and Monitoring Examples

### Health Check
```bash
curl -X GET "http://localhost:5000/health"

# Response:
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000000",
  "version": "1.0.0",
  "services": {
    "database": "healthy",
    "redis": "healthy"
  },
  "environment": "production"
}
```

### Metrics for Monitoring
```bash
curl -X GET "http://localhost:5000/metrics"
# Returns Prometheus-format metrics
```

## Flutter Integration Examples

### Dart/Flutter HTTP Service
```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'https://scheduler.coverdesigner.com';
  static String? _token;

  static void setToken(String token) {
    _token = token;
  }

  static Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    if (_token != null) 'Authorization': 'Bearer $_token',
  };

  // Authentication
  static Future<Map<String, dynamic>> login(String username, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: _headers,
      body: json.encode({
        'username': username,
        'password': password,
      }),
    );

    if (response.statusCode == 200) {
      final data = json.decode(response.body);
      setToken(data['access_token']);
      return data;
    } else {
      throw Exception('Login failed');
    }
  }

  // Get appointment types
  static Future<List<dynamic>> getAppointmentTypes() async {
    final response = await http.get(
      Uri.parse('$baseUrl/appointment-types/'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final data = json.decode(response.body);
      return data['appointment_types'];
    } else {
      throw Exception('Failed to load appointment types');
    }
  }

  // Book appointment
  static Future<Map<String, dynamic>> bookAppointment({
    required int employeeId,
    required int appointmentTypeId,
    required String startTime,
    String? notes,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/appointments/'),
      headers: _headers,
      body: json.encode({
        'employee_id': employeeId,
        'appointment_type_id': appointmentTypeId,
        'start_time': startTime,
        'customer_notes': notes,
      }),
    );

    if (response.statusCode == 201) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to book appointment');
    }
  }

  // Get customer dashboard
  static Future<Map<String, dynamic>> getCustomerDashboard() async {
    final response = await http.get(
      Uri.parse('$baseUrl/dashboard/customer'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load dashboard');
    }
  }
}
```

## Complete Workflow Examples

### Sarah's Booking Flow (Use Case)
```bash
# 1. Sarah registers as a customer
curl -X POST "http://localhost:5000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sarah_writer",
    "email": "sarah@writer.com",
    "password": "sarahpass123",
    "role": "customer"
  }'

# 2. Sarah logs in
TOKEN=$(curl -X POST "http://localhost:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sarah_writer",
    "password": "sarahpass123"
  }' | jq -r '.access_token')

# 3. Sarah views available appointment types
curl -X GET "http://localhost:5000/appointment-types/" \
  -H "Authorization: Bearer $TOKEN"

# 4. Sarah checks available slots for a 2-hour consultation
curl -X GET "http://localhost:5000/schedules/available-slots?date=2024-01-15&appointment_type_id=1" \
  -H "Authorization: Bearer $TOKEN"

# 5. Sarah books her appointment
curl -X POST "http://localhost:5000/appointments/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "employee_id": 2,
    "appointment_type_id": 1,
    "start_time": "2024-01-15T10:00:00",
    "customer_notes": "Fantasy novel cover - dragons and magic themes"
  }'

# 6. Sarah downloads calendar file
curl -X GET "http://localhost:5000/calendar/appointment/1/ical" \
  -H "Authorization: Bearer $TOKEN" \
  --output sarah_appointment.ics

# 7. Sarah gets Google Calendar link
curl -X GET "http://localhost:5000/calendar/google-calendar-url/1" \
  -H "Authorization: Bearer $TOKEN"
```

### David's Management Flow (Bookkeeper)
```bash
# 1. David blocks off personal days
curl -X DELETE "http://localhost:5000/schedules/employee/2/date/2024-01-20" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "notes": "Personal vacation day"
  }'

# 2. David sends notification about new weekend slots
curl -X POST "http://localhost:5000/notifications/send" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN" \
  -d '{
    "recipient_type": "all_customers",
    "title": "New Weekend Slots Available!",
    "message": "We now offer Saturday appointments. Book your weekend slot today!",
    "notification_type": "announcement"
  }'

# 3. David checks revenue analytics
curl -X GET "http://localhost:5000/dashboard/analytics/revenue?period=month" \
  -H "Authorization: Bearer BOOKKEEPER_TOKEN"
```

This comprehensive API guide covers all major use cases and provides ready-to-use examples for integrating with your Cover Designer Appointment Scheduler!