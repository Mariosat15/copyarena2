#!/bin/bash
# CopyArena Network Startup Script
# Starts both frontend and backend to accept connections from other PCs

echo ""
echo "====================================="
echo "   Starting CopyArena for Network Access"
echo "====================================="
echo ""

LOCAL_IP="172.31.93.66"

echo "🚀 Your CopyArena will be accessible at:"
echo "   Frontend: http://$LOCAL_IP:3000"
echo "   Backend:  http://$LOCAL_IP:8000"
echo ""

# Check if we're in the right directory
if [ ! -f "package.json" ]; then
    echo "❌ Error: package.json not found. Please run this script from the CopyArena root directory."
    exit 1
fi

echo "📝 To start your services manually:"
echo ""
echo "🔧 Backend (in terminal 1):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python -c \"import uvicorn; from app import app; uvicorn.run(app, host='0.0.0.0', port=8000)\""
echo ""
echo "🎨 Frontend (in terminal 2):"
echo "   npm run dev -- --host 0.0.0.0 --port 3000"
echo ""
echo "💡 Or use the combined start command:"
echo "   npm start"
echo ""
echo "⚠️  Make sure to update your .env.local file with:"
echo "   VITE_API_URL=http://$LOCAL_IP:8000"
echo ""
