# 🚀 Quick Start Guide - Cover Designer Appointment Scheduler

## Prerequisites
- Docker & Docker Compose installed
- Git
- 4GB RAM minimum

## 1-Minute Setup

### Step 1: Clone and Setup
```bash
git clone <repository-url>
cd flask
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Step 2: Choose Environment
- **Development** (includes pgAdmin, Redis Commander)
- **Production** (includes SSL, monitoring, backups)

### Step 3: Access Your Application
**Development:**
- API: http://localhost:5001
- pgAdmin: http://localhost:5050
- Redis Commander: http://localhost:8081

**Production:**
- API: https://your-domain.com
- Grafana: http://your-server:3000
- Prometheus: http://your-server:9090

## Default Credentials
```
Admin User: admin
Password: admin123
⚠️ CHANGE IMMEDIATELY IN PRODUCTION!
```

## Essential Commands

### Development
```bash
# Start services
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop services
docker-compose -f docker-compose.dev.yml down
```

### Production
```bash
# Start services
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Check health
curl http://localhost:5000/health

# Backup database
docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U postgres appointment_scheduler > backup.sql
```

## API Quick Test
```bash
# Health check
curl http://localhost:5000/health

# Get appointment types
curl http://localhost:5000/appointment-types/

# Register new user
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "role": "customer"
  }'

# Login
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

## Key Features
✅ **Customer Features**: Book appointments, calendar integration, notifications
✅ **Employee Features**: View assigned appointments, manage availability
✅ **Bookkeeper Features**: Full dashboard, analytics, employee management
✅ **Production Ready**: SSL, monitoring, backups, logging
✅ **Mobile Ready**: REST API for Flutter integration

## Troubleshooting

### Database won't connect
```bash
docker-compose -f docker-compose.prod.yml restart postgres
docker-compose -f docker-compose.prod.yml logs postgres
```

### SSL issues
```bash
# Check certificates
openssl x509 -in nginx/ssl/cert.pem -text -noout

# Generate self-signed for testing
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem \
  -out nginx/ssl/cert.pem
```

### Performance issues
```bash
docker stats
docker system prune
```

## Production Checklist
- [ ] Update all passwords in `.env`
- [ ] Install real SSL certificates
- [ ] Configure DNS records
- [ ] Set up email settings
- [ ] Configure firewall
- [ ] Set up monitoring alerts
- [ ] Test backup/restore process

## Next Steps
1. Read the full [README.md](README.md) for detailed documentation
2. Explore the API at `/` endpoint for all available routes
3. Set up your Flutter mobile app integration
4. Configure monitoring and alerts

## Support
- Check logs: `./logs/appointment_scheduler.log`
- View backups: `./backups/`
- Configuration: `./nginx/conf.d/app.conf`

---

**🎉 You're ready to go! Your appointment scheduling system is now running!**