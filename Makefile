# Cover Designer Appointment Scheduler - Makefile

# Variables
DEV_COMPOSE = docker-compose -f docker-compose.dev.yml
PROD_COMPOSE = docker-compose -f docker-compose.prod.yml

# Colors for output
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
NC = \033[0m # No Color

.PHONY: help dev prod stop clean logs backup restore test

# Default target
help: ## Show this help message
	@echo "Cover Designer Appointment Scheduler"
	@echo "====================================="
	@echo ""
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# Development commands
dev: ## Start development environment
	@echo "$(GREEN)Starting development environment...$(NC)"
	$(DEV_COMPOSE) up -d
	@echo "$(GREEN)Development environment is ready!$(NC)"
	@echo "API: http://localhost:5001"
	@echo "pgAdmin: http://localhost:5050"
	@echo "Redis Commander: http://localhost:8081"

dev-build: ## Build and start development environment
	@echo "$(GREEN)Building and starting development environment...$(NC)"
	$(DEV_COMPOSE) up -d --build

dev-logs: ## Show development logs
	$(DEV_COMPOSE) logs -f

dev-stop: ## Stop development environment
	@echo "$(YELLOW)Stopping development environment...$(NC)"
	$(DEV_COMPOSE) down

# Production commands
prod: ## Start production environment
	@echo "$(GREEN)Starting production environment...$(NC)"
	$(PROD_COMPOSE) up -d
	@echo "$(GREEN)Production environment is ready!$(NC)"
	@echo "API: https://your-domain.com"
	@echo "Grafana: http://your-server:3000"

prod-build: ## Build and start production environment
	@echo "$(GREEN)Building and starting production environment...$(NC)"
	$(PROD_COMPOSE) up -d --build

prod-logs: ## Show production logs
	$(PROD_COMPOSE) logs -f

prod-stop: ## Stop production environment
	@echo "$(YELLOW)Stopping production environment...$(NC)"
	$(PROD_COMPOSE) down

# Database commands
init-db: ## Initialize database with sample data
	@echo "$(GREEN)Initializing database...$(NC)"
	$(PROD_COMPOSE) exec app python setup_data.py

backup: ## Create database backup
	@echo "$(GREEN)Creating database backup...$(NC)"
	mkdir -p backups
	$(PROD_COMPOSE) exec postgres pg_dump -U postgres appointment_scheduler > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)Backup created successfully!$(NC)"

restore: ## Restore database from backup (usage: make restore BACKUP_FILE=backup.sql)
	@if [ -z "$(BACKUP_FILE)" ]; then \
		echo "$(RED)Error: Please specify BACKUP_FILE$(NC)"; \
		echo "Usage: make restore BACKUP_FILE=backups/backup_20240115_120000.sql"; \
		exit 1; \
	fi
	@echo "$(YELLOW)Restoring database from $(BACKUP_FILE)...$(NC)"
	$(PROD_COMPOSE) exec -T postgres psql -U postgres appointment_scheduler < $(BACKUP_FILE)
	@echo "$(GREEN)Database restored successfully!$(NC)"

# Monitoring commands
logs: ## Show all service logs
	@echo "$(GREEN)Showing all service logs...$(NC)"
	$(PROD_COMPOSE) logs -f

status: ## Show service status
	@echo "$(GREEN)Service Status:$(NC)"
	$(PROD_COMPOSE) ps

health: ## Check application health
	@echo "$(GREEN)Checking application health...$(NC)"
	@curl -s http://localhost:5000/health | jq . || echo "$(RED)Health check failed$(NC)"

metrics: ## Show application metrics
	@echo "$(GREEN)Application Metrics:$(NC)"
	@curl -s http://localhost:5000/metrics || echo "$(RED)Metrics not available$(NC)"

# Maintenance commands
clean: ## Clean up Docker resources
	@echo "$(YELLOW)Cleaning up Docker resources...$(NC)"
	docker system prune -f
	docker volume prune -f
	@echo "$(GREEN)Cleanup completed!$(NC)"

clean-all: ## Clean up everything including volumes
	@echo "$(RED)WARNING: This will delete all data!$(NC)"
	@read -p "Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ]
	$(PROD_COMPOSE) down -v
	$(DEV_COMPOSE) down -v
	docker system prune -a -f
	docker volume prune -f

update: ## Update application (pull latest images)
	@echo "$(GREEN)Updating application...$(NC)"
	$(PROD_COMPOSE) pull
	$(PROD_COMPOSE) up -d
	@echo "$(GREEN)Update completed!$(NC)"

# Security commands
ssl-cert: ## Generate self-signed SSL certificate
	@echo "$(GREEN)Generating self-signed SSL certificate...$(NC)"
	mkdir -p nginx/ssl
	openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
		-keyout nginx/ssl/key.pem \
		-out nginx/ssl/cert.pem \
		-subj "/C=IL/ST=Center/L=Tel Aviv/O=Cover Designer/CN=scheduler.coverdesigner.com"
	@echo "$(GREEN)SSL certificate generated!$(NC)"

# Testing commands
test: ## Run API tests
	@echo "$(GREEN)Running API tests...$(NC)"
	@curl -s http://localhost:5000/health > /dev/null && echo "$(GREEN)✓ Health check passed$(NC)" || echo "$(RED)✗ Health check failed$(NC)"
	@curl -s http://localhost:5000/ > /dev/null && echo "$(GREEN)✓ API endpoint accessible$(NC)" || echo "$(RED)✗ API endpoint failed$(NC)"
	@curl -s http://localhost:5000/appointment-types/ > /dev/null && echo "$(GREEN)✓ Appointment types endpoint accessible$(NC)" || echo "$(RED)✗ Appointment types endpoint failed$(NC)"

test-dev: ## Test development environment
	@echo "$(GREEN)Testing development environment...$(NC)"
	@curl -s http://localhost:5001/health > /dev/null && echo "$(GREEN)✓ Dev health check passed$(NC)" || echo "$(RED)✗ Dev health check failed$(NC)"
	@curl -s http://localhost:5050 > /dev/null && echo "$(GREEN)✓ pgAdmin accessible$(NC)" || echo "$(RED)✗ pgAdmin failed$(NC)"

# Setup commands
setup: ## Run initial setup script
	@echo "$(GREEN)Running setup script...$(NC)"
	./scripts/setup.sh

env-file: ## Create .env file from template
	@if [ ! -f .env ]; then \
		echo "$(GREEN)Creating .env file from template...$(NC)"; \
		cp .env.example .env; \
		echo "$(YELLOW)Please edit .env file with your settings$(NC)"; \
	else \
		echo "$(YELLOW).env file already exists$(NC)"; \
	fi

# Development helpers
shell: ## Access application shell
	$(PROD_COMPOSE) exec app bash

shell-dev: ## Access development application shell
	$(DEV_COMPOSE) exec app_dev bash

db-shell: ## Access database shell
	$(PROD_COMPOSE) exec postgres psql -U postgres appointment_scheduler

redis-shell: ## Access Redis shell
	$(PROD_COMPOSE) exec redis redis-cli

# Log management
logs-app: ## Show only application logs
	$(PROD_COMPOSE) logs -f app

logs-db: ## Show only database logs
	$(PROD_COMPOSE) logs -f postgres

logs-nginx: ## Show only nginx logs
	$(PROD_COMPOSE) logs -f nginx

# Quick commands
restart: ## Restart all services
	@echo "$(YELLOW)Restarting all services...$(NC)"
	$(PROD_COMPOSE) restart
	@echo "$(GREEN)Services restarted!$(NC)"

restart-app: ## Restart only application
	@echo "$(YELLOW)Restarting application...$(NC)"
	$(PROD_COMPOSE) restart app
	@echo "$(GREEN)Application restarted!$(NC)"

# Installation verification
verify: ## Verify installation and show info
	@echo "$(GREEN)Verifying installation...$(NC)"
	@echo ""
	@echo "Docker version:"
	@docker --version || echo "$(RED)Docker not installed$(NC)"
	@echo ""
	@echo "Docker Compose version:"
	@docker-compose --version || echo "$(RED)Docker Compose not installed$(NC)"
	@echo ""
	@echo "Current directory:"
	@pwd
	@echo ""
	@echo "Environment file:"
	@if [ -f .env ]; then echo "$(GREEN)✓ .env file exists$(NC)"; else echo "$(RED)✗ .env file missing$(NC)"; fi
	@echo ""
	@echo "SSL certificates:"
	@if [ -f nginx/ssl/cert.pem ]; then echo "$(GREEN)✓ SSL certificate exists$(NC)"; else echo "$(YELLOW)! SSL certificate missing (will use self-signed)$(NC)"; fi

# Information commands
info: ## Show system information
	@echo "$(GREEN)System Information:$(NC)"
	@echo "==================="
	@echo "Docker containers:"
	@$(PROD_COMPOSE) ps 2>/dev/null || echo "Production environment not running"
	@echo ""
	@echo "Docker images:"
	@docker images | grep -E "(cover_designer|postgres|redis|nginx)" || echo "No images found"
	@echo ""
	@echo "Disk usage:"
	@df -h . 2>/dev/null || echo "Cannot determine disk usage"
	@echo ""
	@echo "Memory usage:"
	@free -h 2>/dev/null || echo "Cannot determine memory usage"

# Performance commands
performance: ## Show performance metrics
	@echo "$(GREEN)Performance Metrics:$(NC)"
	@echo "===================="
	@docker stats --no-stream 2>/dev/null || echo "Cannot get Docker stats"

# Network commands
network: ## Show network information
	@echo "$(GREEN)Network Information:$(NC)"
	@echo "===================="
	@docker network ls | grep cover_designer || echo "No cover_designer networks found"

# Volume commands
volumes: ## Show volume information
	@echo "$(GREEN)Volume Information:$(NC)"
	@echo "=================="
	@docker volume ls | grep cover_designer || echo "No cover_designer volumes found"