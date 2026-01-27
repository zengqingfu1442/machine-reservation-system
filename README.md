# Sentinel SSH Portal

A production-ready Machine Reservation & SSH Access Management System for DevOps teams.

## Overview

Sentinel SSH Portal is a centralized platform for managing SSH access to machines across your infrastructure. It provides secure key management, role-based access control, and automated SSH configuration deployment.

## Features

- **User Authentication**
  - Local registration and login
  - Feishu (Lark) OAuth2 integration
  - Role-based access control (Admin/User)

- **SSH Key Management**
  - Upload and manage SSH public keys
  - Automatic key deployment to authorized machines
  - Key fingerprint tracking

- **Machine Management**
  - Full CRUD operations for machines
  - Bulk import via Excel files
  - Support for Linux and Windows Server
  - Department-based organization

- **Access Control**
  - Assign machines to users
  - Granular sudo permissions (None/Restricted/Full)
  - Restricted command lists for limited sudo access
  - Automatic user provisioning on target machines

- **Security**
  - Master admin credential for remote operations
  - Automatic SSH key injection
  - Session termination on access revocation
  - Sudo configuration with sshd_config protection

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.12+)
- **Database**: PostgreSQL with async SQLAlchemy
- **SSH Operations**: Paramiko/Fabric
- **Authentication**: JWT with OAuth2
- **Dependency Management**: Poetry

### Frontend
- **Framework**: Next.js 14 (App Router)
- **UI**: React 18, Tailwind CSS
- **Icons**: Lucide React
- **Type Safety**: TypeScript

### DevOps
- **Containerization**: Docker & Docker Compose
- **Database**: PostgreSQL 15
- **Cache**: Redis 7

## Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Frontend  │─────▶│   Backend   │─────▶│  PostgreSQL │
│  (Next.js)  │      │  (FastAPI)  │      │             │
└─────────────┘      └─────────────┘      └─────────────┘
                            │
                            ├─────▶ Redis (Cache)
                            │
                            └─────▶ Target Machines (SSH)
```

### Key Components

1. **Authentication Layer**: JWT-based auth with Feishu OAuth support
2. **API Layer**: RESTful API with automatic OpenAPI documentation
3. **SSH Service**: Remote execution engine for user provisioning
4. **Database Layer**: Async PostgreSQL with SQLAlchemy ORM

## Installation

### Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

### Quick Start with Docker

1. Clone the repository:
```bash
git clone <repository-url>
cd machine-reservation-system
```

2. Create environment file:
```bash
cp backend/.env.example backend/.env
# Edit backend/.env with your configuration
```

3. Start services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/api/v1/docs

### Manual Setup

#### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Poetry:
```bash
pip install poetry
```

3. Install dependencies:
```bash
poetry install
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run database migrations:
```bash
poetry run alembic upgrade head
```

6. Start the server:
```bash
poetry run uvicorn app.main:app --reload
```

#### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment:
```bash
# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local
```

4. Start development server:
```bash
npm run dev
```

## Configuration

### Backend Environment Variables

```env
# Application
APP_NAME=Sentinel SSH Portal
DEBUG=false
API_V1_PREFIX=/api/v1

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/sentinel_ssh

# JWT
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Master SSH Credentials
MASTER_SSH_USER=root
MASTER_SSH_KEY_PATH=/root/.ssh/id_rsa
# MASTER_SSH_PASSWORD=  # Optional

# Feishu OAuth (Optional)
FEISHU_APP_ID=your-app-id
FEISHU_APP_SECRET=your-app-secret
FEISHU_REDIRECT_URI=http://localhost:3000/auth/feishu/callback

# Redis
REDIS_URL=redis://localhost:6379/0
```

### Frontend Environment Variables

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Feishu OAuth Configuration

1. Create a Feishu app at https://open.feishu.cn/

2. Configure OAuth settings:
   - Redirect URI: `http://your-domain:3000/auth/feishu/callback`
   - Scopes: `contact:user.base:readonly`

3. Update backend `.env`:
```env
FEISHU_APP_ID=cli_xxxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxxxxxxx
FEISHU_REDIRECT_URI=http://localhost:3000/auth/feishu/callback
```

4. Users can now sign in with Feishu on the login page

## API Documentation

### Authentication Endpoints

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login with credentials
- `GET /api/v1/auth/me` - Get current user info
- `GET /api/v1/auth/feishu/authorize` - Get Feishu OAuth URL
- `POST /api/v1/auth/feishu/callback` - Handle Feishu callback

### User Endpoints (Admin only)

- `GET /api/v1/users/` - List all users
- `GET /api/v1/users/{id}` - Get user details
- `PATCH /api/v1/users/{id}` - Update user
- `DELETE /api/v1/users/{id}` - Delete user
- `POST /api/v1/users/{id}/make-admin` - Promote to admin

### Public Key Endpoints

- `GET /api/v1/public-keys/` - List user's keys
- `POST /api/v1/public-keys/` - Add new key
- `DELETE /api/v1/public-keys/{id}` - Delete key

### Machine Endpoints (Admin only)

- `GET /api/v1/machines/` - List machines
- `POST /api/v1/machines/` - Create machine
- `GET /api/v1/machines/{id}` - Get machine details
- `PATCH /api/v1/machines/{id}` - Update machine
- `DELETE /api/v1/machines/{id}` - Delete machine
- `POST /api/v1/machines/bulk-import` - Bulk import from Excel
- `GET /api/v1/machines/departments` - List departments

### Assignment Endpoints

- `GET /api/v1/assignments/` - List assignments (Admin)
- `GET /api/v1/assignments/my-machines` - List user's machines
- `POST /api/v1/assignments/` - Create assignment (Admin)
- `PATCH /api/v1/assignments/{id}` - Update assignment (Admin)
- `DELETE /api/v1/assignments/{id}` - Delete assignment (Admin)

Full API documentation available at: http://localhost:8000/api/v1/docs

## Database Schema

### Users
- id, username, email, password_hash
- role (admin/user), is_active
- feishu_id (optional)

### PublicKeys
- id, user_id, name, key_content
- fingerprint, created_at

### Machines
- id, ip, hostname, subnet
- department, os_type (linux/windows)
- status (active/inactive/maintenance)
- ssh_port, description

### Assignments
- id, user_id, machine_id
- sudo_level (none/restricted/full)
- restricted_commands (JSON)
- is_active

## Usage Guide

### For Users

1. **Register/Login**: Create an account or sign in
2. **Add SSH Key**: Upload your public key in Dashboard → SSH Keys
3. **View Machines**: Check assigned machines in Dashboard → My Machines
4. **Connect**: Copy the SSH command and connect to your machines

### For Administrators

1. **Add Machines**: Admin Panel → Manage Machines → Add Machine
2. **Bulk Import**: Use Excel template to import multiple machines
3. **Assign Access**: Admin Panel → Assignments → New Assignment
4. **Set Permissions**: Configure sudo level (None/Restricted/Full)
5. **Manage Users**: Promote users to admin or manage accounts

### Excel Import Format

For bulk machine import, use this format:

| IP | Hostname | Subnet | Department | OS Type | SSH Port | Description |
|----|----------|--------|------------|---------|----------|-------------|
| 192.168.1.100 | server-01 | 192.168.1.0/24 | IT | linux | 22 | Web server |
| 10.0.0.50 | db-server | 10.0.0.0/24 | R&D | linux | 22 | Database |

## Development

### Running Tests

Backend tests:
```bash
cd backend
poetry run pytest
poetry run pytest --cov=app tests/
```

### Code Quality

Backend:
```bash
poetry run black app tests
poetry run ruff check app tests
```

Frontend:
```bash
npm run lint
```

### Project Structure

```
machine-reservation-system/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Config & security
│   │   ├── db/           # Database setup
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   └── main.py       # FastAPI app
│   ├── tests/            # Test suite
│   └── pyproject.toml    # Dependencies
├── frontend/
│   ├── app/              # Next.js pages
│   ├── (components)/     # React components
│   ├── lib/              # Utilities & API client
│   └── package.json      # Dependencies
└── docker-compose.yml    # Docker setup
```

## Security Considerations

1. **Master Credentials**: Store master SSH credentials securely
2. **JWT Secret**: Use a strong, random SECRET_KEY in production
3. **SSH Keys**: Private keys should never be uploaded
4. **Sudo Restrictions**: Carefully configure restricted commands
5. **Network**: Use firewall rules to restrict SSH access
6. **HTTPS**: Always use HTTPS in production

## Troubleshooting

### Backend won't start
- Check PostgreSQL is running
- Verify DATABASE_URL is correct
- Ensure all dependencies are installed

### SSH operations fail
- Verify master SSH credentials
- Check network connectivity to target machines
- Ensure OpenSSH is installed on Windows machines

### Frontend can't connect to backend
- Check NEXT_PUBLIC_API_URL is correct
- Verify backend is running on port 8000
- Check CORS settings in backend

## License

Copyright © 2024 DevOps Team. All rights reserved.

## Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Documentation: See `/docs` directory
- API Docs: http://localhost:8000/api/v1/docs
