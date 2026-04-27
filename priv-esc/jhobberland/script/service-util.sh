#!/bin/bash

# Configuration
LOG_DIR="/tmp/svc_logs"
mkdir -p "$LOG_DIR"

log_event() {
    local msg="$1"
    local timestamp=$(date +'%Y-%m-%d %H:%M:%S')
    
    eval "echo \"[$timestamp] $msg\"" >> "$LOG_DIR/svc.log"
}

generate_service() {
    local NAME="$1"

    if [[ -z "$NAME" ]]; then
        echo "Error: Name required."
        return
    fi

    log_event "Generating template for service: $NAME"

    echo "[Unit]"
    echo "Description=$NAME Service"
    echo "After=network.target"
    echo -e "\n[Service]"
    echo "ExecStart=/usr/bin/$NAME"
    echo "Restart=always"
}

list_services() {
    echo "Active Services:"
    systemctl list-units --type=service --state=running --no-legend | awk '{print $1}'
}

check_running() {
    systemctl is-active --quiet "$1" && echo "Running" || echo "Stopped"
}

case "$1" in
    "gen")    generate_service "$2" ;;
    "ls")     list_services ;;
    "status") check_running "$2" ;;
    *)        echo "Usage: $0 {gen|ls|status} [name]" ;;
esac
