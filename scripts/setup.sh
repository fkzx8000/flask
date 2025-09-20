#!/bin/bash

set -e

echo "🚀 Cover Designer Appointment Scheduler Setup"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Function to generate random password
generate_password() {
    openssl rand -base64 32 | tr -d "=+/" | cut -c1-25
}

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    print_status "Creating .env file from template..."
    cp .env.example .env

    # Generate secure passwords
    POSTGRES_PASSWORD=$(generate_password)
    REDIS_PASSWORD=$(generate_password)
    SECRET_KEY=$(generate_password)
    JWT_SECRET_KEY=$(generate_password)
    SECURITY_PASSWORD_SALT=$(generate_password)
    GRAFANA_PASSWORD=$(generate_password)

    # Replace placeholders in .env file
    sed -i "s/your_super_secure_password_here/${POSTGRES_PASSWORD}/g" .env
    sed -i "s/your_redis_password_here/${REDIS_PASSWORD}/g" .env
    sed -i "s/your_super_secret_key_here_min_32_chars/${SECRET_KEY}/g" .env
    sed -i "s/your_jwt_secret_key_here_min_32_chars/${JWT_SECRET_KEY}/g" .env
    sed -i "s/your_password_salt_here/${SECURITY_PASSWORD_SALT}/g" .env
    sed -i "s/your_grafana_password/${GRAFANA_PASSWORD}/g" .env

    print_status ".env file created with secure passwords"
    print_warning "IMPORTANT: Please edit .env file and update the following:"
    echo "  - MAIL_USERNAME and MAIL_PASSWORD (for email notifications)"
    echo "  - APP_URL (your domain name)"
    echo "  - SSL certificate paths (for HTTPS)"
else
    print_status ".env file already exists"
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p backups logs data nginx/ssl

# Set proper permissions
chmod 755 scripts/*.sh
chmod 600 .env

# Choose environment
echo ""
echo "Which environment do you want to set up?"
echo "1) Development (with pgAdmin and Redis Commander)"
echo "2) Production (with SSL, monitoring, and backups)"
read -p "Enter your choice (1 or 2): " env_choice

case $env_choice in
    1)
        print_status "Setting up development environment..."
        docker-compose -f docker-compose.dev.yml down
        docker-compose -f docker-compose.dev.yml up --build -d

        echo ""
        print_status "Development environment is ready!"
        echo "🌐 Application: http://localhost:5001"
        echo "🗄️  pgAdmin: http://localhost:5050 (admin@coverdesigner.com / admin123)"
        echo "🔴 Redis Commander: http://localhost:8081"
        echo ""
        print_warning "To view logs: docker-compose -f docker-compose.dev.yml logs -f"
        ;;
    2)
        print_status "Setting up production environment..."

        # Check if SSL certificates exist
        if [ ! -f nginx/ssl/cert.pem ] || [ ! -f nginx/ssl/key.pem ]; then
            print_warning "SSL certificates not found. Creating self-signed certificates..."
            openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
                -keyout nginx/ssl/key.pem \
                -out nginx/ssl/cert.pem \
                -subj "/C=IL/ST=Center/L=Tel Aviv/O=Cover Designer/CN=scheduler.coverdesigner.com"
            print_warning "Self-signed certificates created. Replace with real certificates for production!"
        fi

        docker-compose -f docker-compose.prod.yml down
        docker-compose -f docker-compose.prod.yml up --build -d

        # Wait for services to start
        print_status "Waiting for services to start..."
        sleep 30

        # Initialize database
        print_status "Initializing database..."
        docker-compose -f docker-compose.prod.yml exec app python setup_data.py

        echo ""
        print_status "Production environment is ready!"
        echo "🌐 Application: https://localhost (or your configured domain)"
        echo "📊 Grafana: http://localhost:3000 (admin / check .env file for password)"
        echo "📈 Prometheus: http://localhost:9090"
        echo ""
        print_warning "To view logs: docker-compose -f docker-compose.prod.yml logs -f"
        print_warning "Don't forget to:"
        echo "  1. Update your DNS to point to this server"
        echo "  2. Replace self-signed certificates with real ones"
        echo "  3. Configure email settings in .env"
        echo "  4. Set up automated backups"
        ;;
    *)
        print_error "Invalid choice. Please run the script again."
        exit 1
        ;;
esac

echo ""
print_status "Setup completed! 🎉"
echo ""
print_status "Default admin credentials:"
echo "Username: admin"
echo "Password: admin123"
echo ""
print_warning "SECURITY REMINDER:"
echo "1. Change default admin password immediately"
echo "2. Review and update .env file settings"
echo "3. Set up regular backups"
echo "4. Monitor application logs"