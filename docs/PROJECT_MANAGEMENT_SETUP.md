# Project Management Setup Guide

This guide explains how to set up and use the Project Management feature in the FannieMae Developer AutoPilot.

## Overview

The Project Management feature allows you to:
- Create new projects with comprehensive documentation
- Store business context, technical specs, and architecture documents
- Upload documentation files in Markdown format
- Manage project information through a user-friendly UI

## Prerequisites

### 1. PostgreSQL Installation

#### macOS
```bash
# Install PostgreSQL using Homebrew
brew install postgresql@15

# Start PostgreSQL service
brew services start postgresql@15
```

#### Linux (Ubuntu/Debian)
```bash
# Install PostgreSQL
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### Windows
Download and install from: https://www.postgresql.org/download/windows/

### 2. Python Dependencies

Install required packages:
```bash
pip install sqlalchemy psycopg2-binary requests
```

## Database Setup

### Step 1: Create Database

```bash
# Connect to PostgreSQL as superuser
psql postgres

# Create database
CREATE DATABASE fnma_sentiment_analysis;

# Create user (optional)
CREATE USER fnma_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE fnma_sentiment_analysis TO fnma_user;

# Exit psql
\q
```

### Step 2: Configure Database Connection

Set the database URL in your environment:

```bash
# Add to .env file or export as environment variable
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fnma_code_agent"
```

Or for custom user:
```bash
export DATABASE_URL="postgresql://fnma_user:your_password@localhost:5432/fnma_code_agent"
```

### Step 3: Initialize Database Tables

Run the initialization script:

```bash
cd /Users/dineshkumar/Documents/work-llm/fnma-code-agent
python scripts/init_db.py
```

Expected output:
```
============================================================
Database Initialization Script
============================================================

Database URL: postgresql://postgres:postgres@localhost:5432/fnma_code_agent

Creating tables...

✓ Database initialized successfully!

Tables created:
  - projects

You can now start using the application.
```

## Database Schema

The `projects` table has the following structure:

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key (auto-increment) |
| name | VARCHAR(255) | Project name (unique) |
| description | TEXT | Project description |
| business_context | TEXT | Business context document (MD) |
| technical_document | TEXT | Technical specifications (MD) |
| architecture_document | TEXT | Architecture documentation (MD) |
| created_at | TIMESTAMP | Creation timestamp |
| updated_at | TIMESTAMP | Last update timestamp |

## Using the UI Feature

### Creating a New Project

1. **Start the Application**
   ```bash
   cd src/fnma_sentiment_analysis
   python fnma_code_ui.py
   ```

2. **Click "Create New Project"**
   - Located in the sidebar
   - Opens a dialog with project creation form

3. **Fill in Project Information**
   - **Project Name** (required): Unique name for your project
   - **Project Description** (optional): Brief description
   - **Business Context** (optional): Upload `.md` file with business requirements
   - **Technical Document** (optional): Upload `.md` file with technical specs
   - **Architecture Document** (optional): Upload `.md` file with architecture details

4. **Upload Documentation Files**
   - All files must be in Markdown (.md) format
   - Files are read and stored as text in the database
   - You can upload 0 to 3 documentation files

5. **Click "Create Project"**
   - Validates inputs
   - Saves to PostgreSQL database
   - Shows success message with balloons 🎉

### Example Markdown Files

#### business_context.md
```markdown
# Business Context

## Project Overview
E-commerce platform for retail products

## Business Goals
- Increase online sales by 50%
- Improve customer experience
- Reduce cart abandonment

## Key Stakeholders
- Product Manager: Jane Doe
- Business Analyst: John Smith
```

#### technical_document.md
```markdown
# Technical Specifications

## Tech Stack
- Frontend: React + TypeScript
- Backend: Node.js + Express
- Database: PostgreSQL
- Cache: Redis

## API Endpoints
- POST /api/products
- GET /api/products/:id
- PUT /api/products/:id
- DELETE /api/products/:id
```

#### architecture_document.md
```markdown
# System Architecture

## High-Level Architecture
```
[Frontend] → [API Gateway] → [Backend Services] → [Database]
```

## Components
1. Web Application (React)
2. REST API (Express)
3. Database (PostgreSQL)
4. Cache Layer (Redis)
```

## API Endpoints

### Create Project
```http
POST /projects/
Content-Type: application/json

{
  "name": "E-commerce Platform",
  "description": "Full-stack e-commerce solution",
  "business_context": "# Business Context\n...",
  "technical_document": "# Technical Specs\n...",
  "architecture_document": "# Architecture\n..."
}
```

Response (201 Created):
```json
{
  "id": 1,
  "name": "E-commerce Platform",
  "description": "Full-stack e-commerce solution",
  "business_context": "# Business Context\n...",
  "technical_document": "# Technical Specs\n...",
  "architecture_document": "# Architecture\n...",
  "created_at": "2025-02-15T10:30:00",
  "updated_at": "2025-02-15T10:30:00"
}
```

### Get All Projects
```http
GET /projects/
```

### Get Project by ID
```http
GET /projects/1
```

### Update Project
```http
PUT /projects/1
Content-Type: application/json

{
  "name": "Updated Project Name",
  ...
}
```

### Delete Project
```http
DELETE /projects/1
```

## Troubleshooting

### Database Connection Error

**Error:** `could not connect to server`

**Solution:**
```bash
# Check if PostgreSQL is running
pg_isready

# Start PostgreSQL if not running
brew services start postgresql@15  # macOS
sudo systemctl start postgresql     # Linux
```

### Database Does Not Exist

**Error:** `database "fnma_code_agent" does not exist`

**Solution:**
```bash
createdb fnma_sentiment_analysis
```

### Authentication Failed

**Error:** `password authentication failed`

**Solution:**
- Check DATABASE_URL has correct credentials
- Verify PostgreSQL user exists and has proper permissions
- Update pg_hba.conf if needed

### Table Does Not Exist

**Error:** `relation "projects" does not exist`

**Solution:**
```bash
python scripts/init_db.py
```

### UI Shows "Cannot connect to agent server"

**Solution:**
1. Make sure the FastAPI server is running:
   ```bash
   uvicorn Controller.agent_api:app --reload
   ```
2. Check AGENT_URL in .env file
3. Verify server is accessible

## Testing

### Manual Testing

1. **Test Database Connection**
   ```bash
   python -c "from src.fnma_code_agent.Data.db_models import get_session; print('✓ Database connected!')"
   ```

2. **Test API Endpoint**
   ```bash
   curl -X POST http://localhost:8000/projects/ \
     -H "Content-Type: application/json" \
     -d '{"name":"Test Project","description":"Test description"}'
   ```

3. **Verify in Database**
   ```bash
   psql fnma_sentiment_analysis -c "SELECT * FROM projects;"
   ```

### Verify Setup

Run all checks:
```bash
# 1. Database exists
psql -l | grep fnma_sentiment_analysis

# 2. Table exists
psql fnma_sentiment_analysis -c "\dt"

# 3. Can connect from Python
python -c "from src.fnma_code_agent.Data.db_models import get_session; session = get_session(); print('✓ Connection successful!')"
```

## Best Practices

1. **Documentation Format**
   - Use proper Markdown formatting
   - Include headers, lists, and code blocks
   - Keep files organized and readable

2. **Project Names**
   - Use descriptive, unique names
   - Avoid special characters
   - Keep under 255 characters

3. **File Uploads**
   - Ensure files are UTF-8 encoded
   - Validate Markdown syntax before upload
   - Keep file sizes reasonable (< 1MB)

4. **Database Maintenance**
   - Regularly backup the database
   - Monitor database size
   - Clean up unused projects

## Database Backup

### Create Backup
```bash
pg_dump fnma_sentiment_analysis > backup_$(date +%Y%m%d).sql
```

### Restore Backup
```bash
psql fnma_sentiment_analysis < backup_20250215.sql
```

## Summary

You now have:
- ✅ PostgreSQL database set up locally
- ✅ Projects table created
- ✅ API endpoints for project management
- ✅ UI feature to create projects with document uploads
- ✅ Support for Markdown documentation files

Create your first project and start organizing your development work!