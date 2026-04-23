#!/bin/bash
echo "Starting ClickFree AI..."

kill $(lsof -t -i:8000) 2>/dev/null
pkill -f "python3 engine/main.py" 2>/dev/null
pkill -f "target/debug/app" 2>/dev/null
sleep 1

export ANTHROPIC_API_KEY=$(grep ANTHROPIC_API_KEY ~/.zshrc | grep -v "^#" | tail -1 | cut -d'=' -f2)
echo "API Key loaded: ${ANTHROPIC_API_KEY:0:10}..."

cd ~/clickfreeai
ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY python3 engine/main.py &
ENGINE_PID=$!
echo "Engine started (PID $ENGINE_PID)"

echo "Waiting for engine..."
for i in {1..10}; do
  curl -s http://localhost:8000/health > /dev/null && break
  sleep 1
done

echo "Launching dashboard..."
cargo tauri dev
