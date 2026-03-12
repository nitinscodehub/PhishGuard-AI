#!/bin/bash
# PhishGuard AI Launcher for Kali Linux
# Author: Nitin Dhurve (CU Jammu)

echo "🚀 Starting PhishGuard AI on Kali Linux..."

# Activate virtual environment
source venv/bin/activate

# Check if we're in venv
if [[ "$VIRTUAL_ENV" != "" ]]; then
    echo "✅ Virtual environment activated"
else
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

# Function to show menu
show_menu() {
    echo ""
    echo "╔════════════════════════════════════╗"
    echo "║     PHISHGUARD AI LAUNCHER        ║"
    echo "╠════════════════════════════════════╣"
    echo "║ 1. Analyze single URL             ║"
    echo "║ 2. Start API server               ║"
    echo "║ 3. Start Web Dashboard            ║"
    echo "║ 4. Run tests                      ║"
    echo "║ 5. Install Playwright browsers    ║"
    echo "║ 6. Exit                           ║"
    echo "╚════════════════════════════════════╝"
    echo ""
}

# Main loop
while true; do
    show_menu
    read -p "Select option [1-6]: " choice
    
    case $choice in
        1)
            read -p "Enter URL to analyze: " url
            python phishguard.py analyze "$url"
            ;;
        2)
            python phishguard.py serve --port 8000
            ;;
        3)
            python web/dashboard.py
            ;;
        4)
            pytest tests/ -v
            ;;
        5)
            playwright install chromium
            playwright install-deps
            ;;
        6)
            echo "Goodbye! 👋"
            exit 0
            ;;
        *)
            echo "Invalid option"
            ;;
    esac
    
    echo ""
    read -p "Press Enter to continue..."
done
