#!/bin/bash

echo "========================================"
echo "  StudyBuddyBot Launcher"
echo "========================================"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Warning: Virtual environment not found!"
    echo "Run: python -m venv venv"
    echo ""
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Error: .env file not found!"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Run the bot
echo "Starting StudyBuddyBot..."
echo ""
python bot.py
