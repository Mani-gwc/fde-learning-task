
#!/usr/bin/env bash

set -Eeuo pipefail

# Application configuration
APP_NAME="fde-demo"
SERVICE_USER="fde_demo"
APP_DIR="/opt/$APP_NAME"
LOG_DIR="/var/log/$APP_NAME"
VENV_DIR="$APP_DIR/.venv"
ENV_FILE="$APP_DIR/.env"
PORT=8001

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SERVER_PID=""

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"
}

# Report unexpected errors
trap 'log "ERROR: Setup failed at line $LINENO"' ERR

# Clean up the temporary server
cleanup() {
    if [[ -n "$SERVER_PID" ]]; then
        kill "$SERVER_PID" 2>/dev/null || true
        wait "$SERVER_PID" 2>/dev/null || true
        log "Temporary server stopped"
    fi
}

trap cleanup EXIT

# Step 1: Check operating system
if [[ "$(uname -s)" != "Linux" ]]; then
    log "ERROR: This script requires Linux"
    exit 1
fi

# Step 2: Check administrator privileges
if [[ "$EUID" -ne 0 ]]; then
    log "ERROR: Run this script using sudo"
    exit 1
fi

log "Starting FDE server setup"

# Step 3: Check required commands
for command in python3 curl runuser ss; do
    if ! command -v "$command" >/dev/null 2>&1; then
        log "ERROR: $command is not installed"
        exit 1
    fi
done

log "Operating system: $(uname -s)"
log "Python version: $(python3 --version)"

# Step 4: Create a dedicated service user
if id "$SERVICE_USER" >/dev/null 2>&1; then
    log "Service user already exists"
else
    useradd \
        --system \
        --user-group \
        --no-create-home \
        --shell /usr/sbin/nologin \
        "$SERVICE_USER"

    log "Service user created: $SERVICE_USER"
fi

SERVICE_GROUP="$(id -gn "$SERVICE_USER")"

# Step 5: Create application and log directories
mkdir -p "$APP_DIR"
mkdir -p "$LOG_DIR"

# Step 6: Configure ownership and permissions
chown root:"$SERVICE_GROUP" "$APP_DIR"
chown root:"$SERVICE_GROUP" "$LOG_DIR"

chmod 750 "$APP_DIR"
chmod 750 "$LOG_DIR"

log "Application directories created"
log "Directory permissions configured"

# Step 7: Copy application files
install -o root -g "$SERVICE_GROUP" -m 640 \
    "$SCRIPT_DIR/app.py" "$APP_DIR/app.py"

install -o root -g "$SERVICE_GROUP" -m 640 \
    "$SCRIPT_DIR/requirements.txt" \
    "$APP_DIR/requirements.txt"

log "Application files copied"

# Step 8: Configure environment variables
cat > "$ENV_FILE" <<EOF
APP_NAME=$APP_NAME
APP_ENV=development
PORT=$PORT
EOF

chown root:"$SERVICE_GROUP" "$ENV_FILE"
chmod 640 "$ENV_FILE"

log "Environment variables configured"

# Step 9: Create Python virtual environment
if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    python3 -m venv "$VENV_DIR"
    log "Virtual environment created"
else
    log "Virtual environment already exists"
fi

# Step 10: Install Python dependencies
"$VENV_DIR/bin/python" -m pip install \
    -r "$APP_DIR/requirements.txt"

log "Dependencies installed"

# Step 11: Check whether the port is available
if [[ -n "$(ss -H -ltn "sport = :$PORT")" ]]; then
    log "ERROR: Port $PORT is already in use"
    exit 1
fi

# Step 12: Start the application as the service user
log "Starting FastAPI application"

runuser -u "$SERVICE_USER" -- bash -c '
    set -a
    source "$1"
    set +a

    cd "$2"

    exec "$2/.venv/bin/python" -m uvicorn \
        app:app \
        --host 127.0.0.1 \
        --port "$PORT"
' _ "$ENV_FILE" "$APP_DIR" > "$LOG_DIR/server.log" 2>&1 &

SERVER_PID=$!

log "Server launch PID: $SERVER_PID"

# Step 13: Perform health check
HEALTHY=false

for attempt in {1..10}; do

    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        log "ERROR: Server process stopped unexpectedly"
        break
    fi

    if response=$(curl -fsS --max-time 2 \
        "http://127.0.0.1:$PORT/health" 2>/dev/null); then

        log "Health check successful"
        log "Response: $response"

        HEALTHY=true
        break
    fi

    log "Waiting for server: attempt $attempt"
    sleep 1
done

if [[ "$HEALTHY" != "true" ]]; then
    log "ERROR: Health check failed"
    tail -n 20 "$LOG_DIR/server.log"
    exit 1
fi

# Step 14: Verify users and permissions
log "Service user details:"
id "$SERVICE_USER"

log "Directory and file permissions:"
stat -c '%A %U:%G %n' \
    "$APP_DIR" \
    "$LOG_DIR" \
    "$APP_DIR/app.py" \
    "$ENV_FILE"

# Step 15: Finish setup
log "Server setup completed successfully"
