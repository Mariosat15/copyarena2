#!/bin/bash
# CopyArena Network Access Setup Script
# This script configures your PC for remote access to the CopyArena platform

echo ""
echo "====================================="
echo "   CopyArena Network Access Setup"
echo "====================================="
echo ""

# Your PC's IP address
LOCAL_IP="172.31.93.66"
echo "🌐 Your PC IP Address: $LOCAL_IP"
echo ""

# Check if UFW is installed and active
echo "🔥 Configuring firewall..."
if command -v ufw >/dev/null 2>&1; then
    # Open firewall ports for CopyArena
    echo "Opening port 3000 for frontend..."
    sudo ufw allow 3000
    
    echo "Opening port 8002 for backend API..."
    sudo ufw allow 8002
    
    echo "✅ Firewall ports opened successfully!"
else
    echo "⚠️  UFW firewall not found. Ports may already be open or you may need to configure iptables manually."
fi

echo ""
echo "====================================="
echo "   🚀 SETUP COMPLETE!"
echo "====================================="
echo ""
echo "📱 Access your CopyArena platform from other PCs using:"
echo ""
echo "🎨 Frontend (React App):"
echo "   http://$LOCAL_IP:3000"
echo ""
echo "⚙️  Backend API:"
echo "   http://$LOCAL_IP:8002"
echo ""
echo "📋 Next Steps:"
echo "1. Start your CopyArena backend with: python app.py (bind to 0.0.0.0)"
echo "2. Start your frontend with: npm run dev -- --host 0.0.0.0"
echo "3. Connect from other PCs using the URLs above"
echo ""
echo "⚠️  Security Note: Only connect from trusted networks!"
echo ""
