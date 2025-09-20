#!/bin/bash

set -e

# Configuration
BACKUP_DIR="/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="appointment_scheduler_backup_${TIMESTAMP}.sql"
RETENTION_DAYS=${BACKUP_RETENTION_DAYS:-30}

# Database connection info
DB_HOST="postgres"
DB_NAME=${POSTGRES_DB:-appointment_scheduler}
DB_USER=${POSTGRES_USER:-postgres}

echo "Starting backup at $(date)"

# Create backup directory if it doesn't exist
mkdir -p ${BACKUP_DIR}

# Create database backup
echo "Creating database backup..."
pg_dump -h ${DB_HOST} -U ${DB_USER} -d ${DB_NAME} > ${BACKUP_DIR}/${BACKUP_FILE}

# Compress backup
echo "Compressing backup..."
gzip ${BACKUP_DIR}/${BACKUP_FILE}

# Remove old backups
echo "Cleaning up old backups..."
find ${BACKUP_DIR} -name "appointment_scheduler_backup_*.sql.gz" -mtime +${RETENTION_DAYS} -delete

echo "Backup completed successfully: ${BACKUP_FILE}.gz"
echo "Backup size: $(du -h ${BACKUP_DIR}/${BACKUP_FILE}.gz | cut -f1)"

# List recent backups
echo "Recent backups:"
ls -lah ${BACKUP_DIR}/appointment_scheduler_backup_*.sql.gz | tail -5