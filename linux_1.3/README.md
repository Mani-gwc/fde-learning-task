# Server Setup Script

**FDE Topic 1.3 — Linux for Engineers**  
**Date:** 16 December 2026

## Objective

Automate the setup of a Linux application environment using Bash. The script creates a dedicated service user, configures directory ownership and file permissions, sets environment variables, installs Python dependencies, starts a FastAPI application, performs an HTTP health check and records execution results.

## Project Structure

```text
linux_1.3/
├── setup.sh          # Automated server setup
├── app.py            # FastAPI application and health endpoint
├── requirements.txt # Python dependencies
├── execution.log     # Captured setup output
└── README.md         # Project documentation
```

## Environment

- Ubuntu on Windows Subsystem for Linux (WSL 2)
- Python 3.14.4 (observed during execution)
- Bash, curl, FastAPI and Uvicorn
- Administrator privileges through `sudo`

## Setup and Execution

Run the following commands inside Ubuntu, not PowerShell.

### 1. Install prerequisites

```bash
sudo apt update
sudo apt install -y python3 python3-venv curl iproute2
```

### 2. Navigate to the project

```bash
cd /mnt/d/Learn/linux_1.3
```

Adjust the path if the repository is stored elsewhere. Ensure `setup.sh` uses LF line endings.

### 3. Execute the setup script

```bash
chmod +x setup.sh
bash -n setup.sh
set -o pipefail
sudo bash setup.sh 2>&1 | tee execution.log
```

The script requires administrator privileges because it creates a Linux service account and manages files under `/opt` and `/var/log`. Run it in a dedicated learning environment.

## Implementation Workflow

1. Validate the operating system, administrator privileges and required commands.
2. Create or reuse the dedicated `fde_demo` service user.
3. Create application and log directories.
4. Configure ownership and file permissions.
5. Copy application files and create the `.env` configuration.
6. Create or reuse a Python virtual environment and install dependencies.
7. Verify that port 8001 is available.
8. Launch FastAPI using Uvicorn under the service user.
9. Perform an HTTP health check with curl.
10. Display user details and permissions, and clean up the temporary server process.

## Application Configuration

| Setting | Value |
| --- | --- |
| Application name | `fde-demo` |
| Service user | `fde_demo` |
| Application directory | `/opt/fde-demo` |
| Log directory | `/var/log/fde-demo` |
| Virtual environment | `/opt/fde-demo/.venv` |
| Environment file | `/opt/fde-demo/.env` |
| Application environment | `development` |
| Host | `127.0.0.1` |
| Port | `8001` |

## Ownership and Permissions

The service account belongs to the `fde_demo` group. Application directories and configuration files are owned by root, with restricted group access.

The following permissions were observed in the execution log:

| Resource | Owner:Group | Mode | Access |
| --- | --- | --- | --- |
| `/opt/fde-demo` | `root:fde_demo` | `750` | Owner full access; group read and traverse |
| `/var/log/fde-demo` | `root:fde_demo` | `750` | Owner full access; group read and traverse |
| `/opt/fde-demo/app.py` | `root:fde_demo` | `640` | Owner read/write; group read |
| `/opt/fde-demo/.env` | `root:fde_demo` | `640` | Owner read/write; group read |

Other users receive no access through these permission bits. The service account can read application code and configuration but cannot modify these root-owned files.

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Application information |
| GET | `/health` | Health status and environment information |

The setup script checks `http://127.0.0.1:8001/health` while the temporary server is running.

Actual health response:

```json
{
  "status": "healthy",
  "application": "fde-demo",
  "environment": "development"
}
```

The script stops the temporary server when it exits. The endpoint is not intended to remain available after the setup finishes.

## Execution Results

The initial end-to-end run succeeded in Ubuntu WSL on 16 December 2026.

| Check | Observed result |
| --- | --- |
| Service user creation | Successful |
| Directory creation and ownership | Successful |
| File permissions | Correct (750 and 640) |
| Environment configuration | Successful |
| Virtual environment creation | Successful |
| Dependency installation | Successful |
| FastAPI startup | Successful |
| HTTP health check | Successful |
| Temporary server cleanup | Script reported successful cleanup |

Selected lines from the actual execution log:

```text
[2026-12-16 13:51:28] Starting FDE server setup
[2026-12-16 13:51:28] Python version: Python 3.14.4
[2026-12-16 13:51:28] Service user created: fde_demo
[2026-12-16 13:51:46] Health check successful
[2026-12-16 13:51:46] Response: {"status":"healthy","application":"fde-demo","environment":"development"}
[2026-12-16 13:51:46] Server setup completed successfully
[2026-12-16 13:51:48] Temporary server stopped
```

## Additional Verification

```bash
id fde_demo
sudo stat -c '%A %U:%G %n' /opt/fde-demo /var/log/fde-demo /opt/fde-demo/app.py /opt/fde-demo/.env
sudo cat /var/log/fde-demo/server.log
ss -ltn 'sport = :8001'
```

To check repeat execution without overwriting the first run's evidence:

```bash
set -o pipefail
sudo bash setup.sh 2>&1 | tee execution-rerun.log
```

The second run should reuse the service user and virtual environment. A repeat-run test and a separate clean Linux VM assessment have not yet been evidenced by the supplied log.

## Learning Outcomes

- Linux file system navigation and directory structure
- User and group management
- File ownership and permissions using `chown`, `chmod` and `stat`
- Bash variables, functions, conditions, loops and error handling
- Environment variables and configuration files
- Python virtual environments and dependency management
- Background process management and cleanup
- HTTP health checks and execution logging
- Least-privilege service execution and repeatable setup design

## Conclusion

The server setup script successfully automated application setup and verified the FastAPI health endpoint in Ubuntu WSL. It demonstrates Linux administration and shell scripting fundamentals relevant to backend deployments. A dedicated clean-VM run is still required if the curriculum assessment specifically requires that environment. This is a temporary deployment exercise, not a persistent production service.