# 🚀 HR System Production Deployment Guide

## 📋 Overview

This guide provides step-by-step instructions for deploying the HR Management System to production using Docker, PostgreSQL, Redis, and nginx.

## 🏗️ Production Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx         │    │   Django App    │    │   PostgreSQL    │
│   (Reverse      │◄──►│   (Gunicorn)    │◄──►│   Database      │
│    Proxy)       │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   SSL/TLS       │    │   Celery Worker │    │   Redis Cache    │
│   Certificates  │    │   (Async Tasks) │◄──►│   & Sessions     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
                                                       ▼
                                            ┌─────────────────┐
                                            │   Celery Beat    │
                                            │   (Periodic      │
                                            │    Tasks)        │
                                            └─────────────────┘
```

## 📦 Prerequisites

- Docker and Docker Compose installed
- Domain name (optional but recommended)
- SSL certificate (Let's Encrypt recommended)
- SMTP email service configured

## 🚀 Quick Deployment

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd django-job-portal-master

# Create production environment file
cp .env.prod.example .env.prod

# Edit environment variables
nano .env.prod
```

### 2. Configure Environment Variables

Edit `.env.prod` with your production values:

```bash
# Django Settings
DEBUG=False
SECRET_KEY=your-super-secret-key-here-change-this-in-production
SITE_ID=1

# Database Settings
DB_PASSWORD=your-secure-database-password-here

# Email Settings
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password-here
DEFAULT_FROM_EMAIL=noreply@yoursite.com

# Domain and Security
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
CSRF_TRUSTED_ORIGINS=https://your-domain.com,https://www.your-domain.com
```

### 3. SSL Certificate Setup (Optional)

For production SSL certificates:

```bash
# Install certbot
sudo apt-get install certbot

# Get SSL certificate (replace with your domain)
sudo certbot certonly --standalone -d your-domain.com

# Copy certificates to nginx directory
sudo mkdir -p ssl
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ssl/
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem ssl/
```

### 4. Deploy with Docker Compose

```bash
# Build and start all services
docker-compose -f docker-compose.prod.yml up -d

# Check service status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f web
```

### 5. Initial Database Setup

```bash
# Run database migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Create superuser
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# Collect static files
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

## 🔧 Service Management

### Start Services
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Stop Services
```bash
docker-compose -f docker-compose.prod.yml down
```

### Restart Services
```bash
docker-compose -f docker-compose.prod.yml restart
```

### Update Deployment
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose -f docker-compose.prod.yml up -d --build
```

### Monitor Services
```bash
# View all service logs
docker-compose -f docker-compose.prod.yml logs -f

# View specific service logs
docker-compose -f docker-compose.prod.yml logs -f web

# Check resource usage
docker stats

# Redis Commander (for debugging)
# Access at http://your-domain.com:8081
```

## 🔒 Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Use strong DB_PASSWORD
- [ ] Configure SSL/TLS certificates
- [ ] Set ALLOWED_HOSTS correctly
- [ ] Configure CSRF_TRUSTED_ORIGINS
- [ ] Enable firewall rules
- [ ] Regularly update Docker images
- [ ] Monitor logs for security issues
- [ ] Use environment variables for sensitive data

## 📊 Monitoring & Maintenance

### Health Checks
```bash
# Application health check
curl https://your-domain.com/health/

# Database connectivity
docker-compose -f docker-compose.prod.yml exec db pg_isready -U hr_user -d hr_system_prod
```

### Backup Strategy
```bash
# Database backup
docker-compose -f docker-compose.prod.yml exec db pg_dump -U hr_user hr_system_prod > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore database
docker-compose -f docker-compose.prod.yml exec -T db psql -U hr_user -d hr_system_prod < backup_file.sql
```

### Log Management
```bash
# View application logs
docker-compose -f docker-compose.prod.yml logs -f web

# View nginx logs
docker-compose -f docker-compose.prod.yml logs -f nginx

# Rotate logs (configure logrotate)
sudo logrotate /etc/logrotate.d/docker
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Database Connection Failed
```bash
# Check database service
docker-compose -f docker-compose.prod.yml ps db

# Check database logs
docker-compose -f docker-compose.prod.yml logs db

# Verify environment variables
docker-compose -f docker-compose.prod.yml exec web env | grep DB_
```

#### 2. Email Not Sending
```bash
# Check email configuration
docker-compose -f docker-compose.prod.yml exec web python manage.py shell -c "from django.core.mail import send_mail; send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])"

# Check Celery worker status
docker-compose -f docker-compose.prod.yml ps celery_worker
```

#### 3. WebSocket Connections Failing
```bash
# Check Daphne/ASGI logs
docker-compose -f docker-compose.prod.yml logs web

# Verify Redis connectivity
docker-compose -f docker-compose.prod.yml exec redis redis-cli ping
```

#### 4. Static Files Not Loading
```bash
# Collect static files
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput

# Check nginx configuration
docker-compose -f docker-compose.prod.yml exec nginx nginx -t
```

### Performance Optimization

#### Database Optimization
```sql
-- Create indexes for better performance
CREATE INDEX CONCURRENTLY idx_job_posted_date ON hr_system_job (posted_date);
CREATE INDEX CONCURRENTLY idx_application_applied_date ON hr_system_jobapplication (applied_date);
CREATE INDEX CONCURRENTLY idx_interview_date ON hr_system_interview (interview_date);
```

#### Cache Configuration
```python
# Add to settings.py for Redis caching
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://redis:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

## 📈 Scaling

### Horizontal Scaling
```bash
# Scale web application
docker-compose -f docker-compose.prod.yml up -d --scale web=3

# Scale Celery workers
docker-compose -f docker-compose.prod.yml up -d --scale celery_worker=4
```

### Load Balancing
```nginx
upstream hr_app {
    server web:8000;
    server web2:8000;
    server web3:8000;
}
```

## 🔄 Backup & Recovery

### Automated Backups
```bash
# Create backup script
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
docker-compose -f /path/to/docker-compose.prod.yml exec -T db pg_dump -U hr_user hr_system_prod > $BACKUP_DIR/db_backup_$DATE.sql

# File backup
tar -czf $BACKUP_DIR/files_backup_$DATE.tar.gz /opt/hr_system/mediafiles/

# Clean old backups (keep last 7 days)
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

### Disaster Recovery
```bash
# Stop services
docker-compose -f docker-compose.prod.yml down

# Restore database
docker-compose -f docker-compose.prod.yml exec -T db psql -U hr_user -d hr_system_prod < latest_backup.sql

# Restore files
tar -xzf latest_files_backup.tar.gz -C /opt/hr_system/

# Start services
docker-compose -f docker-compose.prod.yml up -d
```

## 📞 Support & Maintenance

### Regular Maintenance Tasks
- [ ] Monitor disk space usage
- [ ] Review and rotate logs
- [ ] Update Docker images monthly
- [ ] Backup verification
- [ ] Security updates
- [ ] Performance monitoring

### Emergency Contacts
- [ ] System administrator
- [ ] Database administrator
- [ ] DevOps team
- [ ] Security team

---

## 🎯 Production Checklist

- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Database initialized and migrated
- [ ] Superuser account created
- [ ] Static files collected
- [ ] Services running and healthy
- [ ] Backups configured
- [ ] Monitoring alerts set up
- [ ] Domain DNS configured
- [ ] Firewall rules configured

**Your HR Management System is now production-ready! 🚀**
