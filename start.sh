#!/bin/bash
# Quick start script for Unsiloed Multi-Agent Platform

echo "🚀 Starting Unsiloed Multi-Agent Platform..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it and add your UNSILOED_API_KEY"
fi

# Activate virtual environment
source venv/bin/activate

echo "📦 Checking dependencies..."
python3 -c "import fastapi, streamlit" 2>/dev/null || {
    echo "❌ Dependencies not installed!"
    echo "Please run: pip install -r requirements.txt"
    exit 1
}

echo "✅ Dependencies OK"
echo ""

# Start backend
echo "🔧 Starting FastAPI backend on http://localhost:8000..."
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to initialize..."
sleep 10

# Check if backend is running
if curl -s http://localhost:8000/ > /dev/null; then
    echo "✅ Backend is running (PID: $BACKEND_PID)"
    echo "   API: http://localhost:8000"
    echo "   Docs: http://localhost:8000/docs"
    echo ""
    
    # Start frontend
    echo "🎨 Starting Streamlit frontend on http://localhost:8501..."
    echo ""
    echo "📝 To stop the servers:"
    echo "   Backend: kill $BACKEND_PID"
    echo "   Frontend: Press Ctrl+C in the Streamlit window"
    echo ""
    
    streamlit run frontend.py
else
    echo "❌ Backend failed to start. Check backend.log for errors."
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi
