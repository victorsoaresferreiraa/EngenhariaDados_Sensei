# 🏢 Monitor de Preços Corporativo

## Overview

The Monitor de Preços Corporativo is a comprehensive ETL (Extract, Transform, Load) system designed for enterprise-grade data engineering education. This system simulates a real corporate price monitoring solution that collects product prices from external sources, processes and stores them in a data warehouse, and provides executive dashboards with business intelligence.

The project demonstrates professional data engineering practices including automated data pipelines, data quality validation, system monitoring, and executive reporting. It's built as an educational tool to teach practical data engineering skills in a corporate context.

## User Preferences

Preferred communication style: Simple, everyday language.

Educational focus: Transform every function into comprehensive Python tutorials with detailed explanations like a teacher would provide. User wants to go from basic Python knowledge to expert level through this project.

Documentation style: Rich, detailed explanations for all functions explaining not just WHAT they do, but WHY and HOW to use the concepts professionally. Include practical examples and best practices.

## System Architecture

### Core Design Patterns

**ETL Pipeline Architecture**: The system follows a classic Extract-Transform-Load pattern with separate, modular components for each stage. This separation of concerns allows for independent scaling and maintenance of each component.

**Data Warehouse Modeling**: Uses dimensional modeling with SQLAlchemy ORM, implementing fact and dimension tables for optimal analytical queries. The schema includes Products (dimension) and PriceHistory (fact) tables with proper relationships.

**Configuration Management**: Centralized configuration using Pydantic BaseSettings with environment variable support, enabling different configurations for development, staging, and production environments.

**Logging and Monitoring**: Structured logging using Loguru with JSON formatting, automatic log rotation, and multiple output destinations. System metrics collection for performance monitoring and alerting.

### Frontend Architecture

**Dashboard Framework**: Built with Streamlit for rapid development of interactive dashboards. Uses Plotly for professional-grade visualizations and charts suitable for executive reporting.

**Component-Based Design**: Modular dashboard components that can be reused across different views, following corporate UI/UX standards with consistent color schemes and branding.

### Backend Architecture

**Async Processing**: Supports asynchronous operations for data extraction to handle multiple data sources efficiently without blocking the main application.

**Job Scheduling**: Uses APScheduler for automated ETL pipeline execution with configurable intervals, error handling, and job monitoring.

**Data Quality Framework**: Comprehensive validation system with custom rules, automatic data quality scoring, and detailed reporting for compliance monitoring.

### Data Storage Solutions

**SQLAlchemy ORM**: Database abstraction layer supporting multiple database backends (SQLite for development, PostgreSQL for production) with connection pooling and transaction management.

**Schema Design**: Implements audit trails with created_at/updated_at timestamps, soft deletes, and metadata tracking for complete data lineage.

**Data Warehouse Pattern**: Fact and dimension tables optimized for analytical queries with proper indexing strategies.

### Authentication and Authorization

The current implementation focuses on data pipeline functionality rather than user authentication, making it suitable for internal corporate tools where authentication is handled at the infrastructure level.

## External Dependencies

### Web Scraping and HTTP
- **requests**: HTTP library for web scraping and API calls
- **beautifulsoup4**: HTML parsing for price extraction from e-commerce sites
- **urllib**: URL parsing and validation utilities

### Data Processing and Analytics
- **pandas**: Data manipulation and analysis framework
- **numpy**: Numerical computing for statistical operations
- **plotly**: Interactive visualization library for charts and graphs

### Database and ORM
- **sqlalchemy**: Database ORM for data warehouse operations
- **pydantic**: Data validation and settings management with type checking

### Dashboard and UI
- **streamlit**: Web application framework for dashboard development
- **plotly**: Visualization components for executive dashboards

### Monitoring and Logging
- **loguru**: Structured logging with automatic rotation and filtering
- **psutil**: System monitoring for performance metrics collection

### Task Scheduling
- **apscheduler**: Advanced job scheduling for automated ETL pipeline execution

### Development and Testing
- **pytest**: Testing framework for unit and integration tests
- **poetry**: Dependency management and packaging tool

### System Integration
The system is designed to be deployed in corporate environments with support for:
- Environment-specific configurations
- Docker containerization (infrastructure level)
- CI/CD pipeline integration
- Monitoring and alerting systems
- Data backup and recovery procedures

All external dependencies are production-ready libraries commonly used in enterprise environments, ensuring reliability and long-term support.

## Project Documentation

### Core Documentation Files

**`.gitignore`**: Comprehensive exclusion file protecting sensitive data, credentials, logs, and temporary files from version control. Includes Python-specific patterns, database files, environment variables, and project-specific data directories.

**`.env.example`**: Template file showing all required environment variables with examples and documentation. Users copy this to `.env` and configure their specific settings. Never commit the actual `.env` file.

**`README.md`**: Complete project documentation including:
- Professional project overview with badges
- Architecture explanation and technology stack
- Installation and configuration instructions
- Usage examples and API documentation
- Monitoring, testing, and deployment guides
- Contribution guidelines and license information

### Documentation Standards

- **Security First**: All sensitive information properly excluded from version control
- **Professional Presentation**: README formatted for corporate environments with clear sections
- **Comprehensive Setup**: Step-by-step instructions from clone to deployment
- **Educational Focus**: Rich explanations suitable for learning and reference
- **Maintenance Ready**: Clear contribution guidelines and code standards

## Enterprise-Grade Project Structure

### Development Infrastructure

**`pyproject.toml`**: Modern Python packaging configuration with development dependencies, build settings, and tool configurations. Replaces setup.py and requirements.txt with a unified configuration approach.

**`Makefile`**: Automation commands for common development tasks including testing, formatting, deployment, and Docker operations. Provides consistent interface across different environments.

**`.pre-commit-config.yaml`**: Automated code quality checks before commits including formatting (Black), linting (Flake8), type checking (MyPy), and security scanning (Bandit).

**`pytest.ini`**: Comprehensive test configuration with coverage requirements, custom markers, and reporting options suitable for enterprise CI/CD pipelines.

### Containerization and Deployment

**`Dockerfile`**: Multi-stage Docker build optimized for production with security best practices, non-root user, and health checks.

**`docker-compose.yml`**: Complete development stack including PostgreSQL, Redis, Nginx, Prometheus, and Grafana for full-stack local development.

**`docker-compose.dev.yml`**: Development-specific overrides with additional tools like pgAdmin, MailHog, and Jupyter for enhanced development experience.

**`.dockerignore`**: Optimized exclusion patterns for Docker builds, reducing image size and preventing sensitive data inclusion.

### CI/CD and Quality Assurance

**`.github/workflows/ci.yml`**: Comprehensive GitHub Actions pipeline with code quality checks, multi-version testing, security scanning, and automated deployment to staging/production.

**Legal and Compliance Files**: LICENSE (MIT), CODE_OF_CONDUCT.md, CONTRIBUTING.md, SECURITY.md, and CHANGELOG.md for open source compliance and professional project management.

### Project Management

All files follow enterprise standards with comprehensive documentation, security considerations, and automation-first approach suitable for corporate environments and open source projects.