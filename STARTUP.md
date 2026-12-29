# 🚀 ACOS Startup Guide

## Quick Start Options

### Option 1: Windows One-Click (Easiest)
Simply double-click `quickstart.bat` in the ACOS folder. This will:
- ✅ Check if Python and Node.js are installed
- ✅ Set up the Python virtual environment
- ✅ Install all dependencies automatically
- ✅ Start both backend and frontend servers
- ✅ Open your browser to the application
- ✅ Display all important URLs

### Option 2: Cross-Platform Command
Run this command from the ACOS folder:
```bash
npm start
```

This works on Windows, Mac, and Linux with the same automatic setup.

### Option 3: One-Time Setup
Run this once to set everything up:
```bash
npm run setup
```

Then start anytime with:
```bash
npm run dev
```

## Manual Startup (If Needed)

### Backend Only
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows: venv\Scripts\activate.bat
pip install -r requirements.txt
python main.py
```

### Frontend Only
```bash
cd frontend
npm install
npm start
```

## What Gets Started

- **Backend Server**: `http://localhost:8000`
  - FastAPI backend with cognitive systems
  - WebSocket connection for real-time updates
  - API documentation at `/docs`

- **Frontend Server**: `http://localhost:3000`
  - React + Three.js 3D interface
  - Real-time cognitive visualization
  - Multi-modal input panel

## Troubleshooting

### "Python not found"
- Download Python from https://www.python.org/downloads/
- Install with "Add to PATH" option checked

### "Node.js not found"
- Download Node.js from https://nodejs.org/
- Install the LTS version

### Port already in use
- Backend uses port 8000
- Frontend uses port 3000
- Change these in the respective config files if needed

### Dependencies fail to install
- Try running: `npm run setup`
- Or manually install each part:
  ```bash
  cd backend && pip install -r requirements.txt
  cd ../frontend && npm install
  ```

## Stopping the Servers

### Using One-Click Script
- Close the "ACOS Backend" and "ACOS Frontend" windows that opened

### Using npm start
- Press `Ctrl+C` in the terminal

### Manual Windows
- Close the terminal windows or press `Ctrl+C`

## Next Steps

Once ACOS is running:

1. **Open the Interface**: Navigate to `http://localhost:3000`
2. **Explore the 3D Space**: Use mouse to rotate, zoom, and pan
3. **Try Voice Input**: Click the microphone icon
4. **Ask Questions**: Type in the input panel
5. **Watch the Cognitive Loop**: See the system move through phases

## Advanced Options

### Development Mode
```bash
npm run dev
```
Runs both servers with hot-reload for development.

### Production Build
```bash
npm run build
```
Creates optimized production build of the frontend.

### Clean Start
Delete `venv` folder and `node_modules` folders, then run setup again.

## System Requirements

- **OS**: Windows 10+, macOS 10.14+, Linux
- **Python**: 3.8 or higher
- **Node.js**: 16 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **GPU**: Recommended for smooth 3D rendering

## Support

If you encounter issues:
1. Check that Python and Node.js are in your PATH
2. Ensure ports 3000 and 8000 are available
3. Try the manual setup steps
4. Check the README.md for detailed documentation

---

**Enjoy your ACOS experience! 🧠✨**
