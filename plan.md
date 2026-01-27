Role: You are a Senior Full-Stack Engineer and DevOps Expert.
Task: Create a complete, production-ready "Machine Reservation & SSH Access Management System".

Project Name: sentinel-ssh-portal
Tech Stack:
- Frontend: Next.js (App Router), React, Tailwind CSS, Lucide React (icons). All pages support English and Chinese language toggle button.
- Backend: Python3.12, Python FastAPI, Poetry for dependency management, Paramiko/Fabric (for SSH), SQLAlchemy (async).
- Database: PostgreSQL.
- Deployment: Docker, docker-compose.

Core Functional Requirements:
1. Authentication: 
   - Landing page with a modern UI.
   - Create Admin user with the following config in backend/.env file. 
     ```# Administrator
     ADMIN_USERNAME=admin
     ADMIN_EMAIL=admin@example.com
     ADMIN_PASSWORD
     ```
   - User Registration/Login.
   - Feishu (Lark) OAuth2 Integration (implement the flow/routes).
   - Role-Based Access Control (RBAC): Admin and Regular User.

2. User Dashboard:
   - SSH Public Key Management: Upload, Delete, View.
   - List of bound machines: Display IP, OS type, Department, and SSH connection strings.

3. Admin Dashboard:
   - Full Machine CRUD: IP(required), Administrator username(required) and password or ssh private key(password or ssh private key is required), Subnet Mask(optional), Department (Finance, IT, R&D, Test, Sales, etc.)(optional), OS (Linux/Windows Server, required).
   - Bulk Import: Support Excel (.xlsx) file upload to batch add machines.
   - Machine Assignment: Assign machines to specific users with Sudo permission settings.
   - Sudo Control: Option for "Full Sudo" or "Restricted Sudo" (e.g., only 'apt update/install/remove'). 
   - Note: Sudo restriction should not allow modifying sshd_config.

4. Backend Remote Execution Logic:
   - By default, use the machine's Administrator username and password or ssh private key (configured in machine information) to connect to target machines.
   - On Binding: Create a local OS user (matching the web username), inject the user's public key into `~/.ssh/authorized_keys`, and configure `/etc/sudoers.d/` for permissions.
   - On Unbinding: Remove the user's SSH key, and terminate all active SSH sessions for that specific user (`pkill -u username`).
   - Support both Linux and Windows Server (Assuming OpenSSH is installed on Windows).

5. Database Schema:
   - Users (id, username, password_hash, role, feishu_id).
   - PublicKeys (id, user_id, key_content, name).
   - Machines (id, ip, subnet, department, os_type, status).
   - Assignments (id, user_id, machine_id, sudo_level, restricted_commands).

Project Structure & Deliverables:
1. Directory layout: `/frontend`, `/backend`, `/docker`.
2. Backend: Complete FastAPI app with CRUD endpoints, Pydantic models, and Pytest suites for all endpoints.
3. Frontend: Responsive UI using Next.js and Tailwind, integrated with the backend API.
4. DevOps: `Dockerfile.frontend`, `Dockerfile.backend`, `docker-compose.yml`.
5. Documentation: A comprehensive `README.md` including:
   - Architecture overview.
   - Setup instructions (Poetry, Docker).
   - API documentation summary.
   - Feishu OAuth configuration guide.

Instructions for Execution:
- Step 1: Initialize the project structure and Git.
- Step 2: Set up the Backend with Poetry and PostgreSQL connection.
- Step 3: Implement the SSH/Remote logic and Admin/User APIs.
- Step 4: Create the Next.js frontend with all required views.
- Step 5: Write Pytests and ensure all tests pass.
- Step 6: Generate Docker and README files.

Please execute shell commands to create the files and verify the structure. Start by initializing the repository.
