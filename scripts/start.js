#!/usr/bin/env node

const { spawn, exec } = require('child_process');
const path = require('path');
const fs = require('fs');

console.log('====================================');
console.log('ACOS - Artificial Cognitive OS');
console.log('====================================');
console.log('');

const colors = {
    reset: '\x1b[0m',
    red: '\x1b[31m',
    green: '\x1b[32m',
    yellow: '\x1b[33m',
    blue: '\x1b[34m',
    cyan: '\x1b[36m'
};

function log(message, color = 'reset') {
    console.log(`${colors[color]}${message}${colors.reset}`);
}

function checkCommand(command) {
    return new Promise((resolve) => {
        exec(command, (error) => {
            resolve(!error);
        });
    });
}

async function setupBackend() {
    log('[1/4] Setting up backend...', 'cyan');
    
    const backendPath = path.join(__dirname, '..', 'backend');
    process.chdir(backendPath);
    
    // Create virtual environment if it doesn't exist
    if (!fs.existsSync('venv')) {
        log('    Creating Python virtual environment...', 'yellow');
        await new Promise((resolve, reject) => {
            const isWindows = process.platform === 'win32';
            const venvCmd = isWindows ? 'python' : 'python3';
            const venv = spawn(venvCmd, ['-m', 'venv', 'venv'], { stdio: 'inherit' });
            
            venv.on('close', (code) => {
                if (code === 0) resolve();
                else reject(new Error(`Virtual environment creation failed with code ${code}`));
            });
        });
    }
    
    // Install dependencies
    log('    Installing Python dependencies...', 'yellow');
    log('    NOTE: First run will download AI models (this may take several minutes)', 'yellow');
    const isWindows = process.platform === 'win32';
    const pipCmd = isWindows ? 'venv\\Scripts\\pip.exe' : 'venv/bin/pip';
    
    await new Promise((resolve, reject) => {
        const pip = spawn(pipCmd, ['install', '-r', 'requirements.txt'], { stdio: 'inherit' });
        
        pip.on('close', (code) => {
            if (code === 0) resolve();
            else reject(new Error(`Pip install failed with code ${code}`));
        });
    });
    
    // Start backend
    log('    Starting backend server...', 'yellow');
    const pythonCmd = isWindows ? 'venv\\Scripts\\python.exe' : 'venv/bin/python';
    const backend = spawn(pythonCmd, ['main.py'], {
        stdio: 'inherit',
        shell: true
    });
    
    return backend;
}

async function setupFrontend() {
    log('[2/4] Setting up frontend...', 'cyan');
    
    const frontendPath = path.join(__dirname, '..', 'frontend');
    process.chdir(frontendPath);
    
    // Install dependencies if needed
    if (!fs.existsSync('node_modules')) {
        log('    Installing Node.js dependencies...', 'yellow');
        await new Promise((resolve, reject) => {
            const npm = spawn('npm', ['install'], { stdio: 'inherit' });
            
            npm.on('close', (code) => {
                if (code === 0) resolve();
                else reject(new Error(`NPM install failed with code ${code}`));
            });
        });
    }
    
    // Start frontend
    log('    Starting frontend server...', 'yellow');
    const frontend = spawn('npm', ['start'], {
        stdio: 'inherit',
        shell: true
    });
    
    return frontend;
}

async function main() {
    try {
        // Check prerequisites
        log('Checking prerequisites...', 'cyan');
        
        const hasPython = await checkCommand(process.platform === 'win32' ? 'python --version' : 'python3 --version');
        const hasNode = await checkCommand('node --version');
        
        if (!hasPython) {
            log('ERROR: Python is not installed', 'red');
            log('Please install Python 3.8+ from https://www.python.org/', 'yellow');
            process.exit(1);
        }
        
        if (!hasNode) {
            log('ERROR: Node.js is not installed', 'red');
            log('Please install Node.js from https://nodejs.org/', 'yellow');
            process.exit(1);
        }
        
        log('✓ Prerequisites check passed', 'green');
        console.log('');
        
        // Create data directory
        const dataPath = path.join(__dirname, '..', 'backend', 'data');
        if (!fs.existsSync(dataPath)) {
            fs.mkdirSync(dataPath, { recursive: true });
        }
        
        // Setup and start backend
        const backend = await setupBackend();
        
        // Wait for backend to start (increased for model loading)
        log('    Waiting for backend to initialize (may take a few minutes on first run)...', 'yellow');
        await new Promise(resolve => setTimeout(resolve, 10000));
        
        // Setup and start frontend
        const frontend = await setupFrontend();
        
        console.log('');
        log('====================================', 'cyan');
        log('ACOS is now running!', 'cyan');
        log('====================================', 'cyan');
        console.log('');
        log('🌐 Frontend: http://localhost:3000', 'green');
        log('🔧 Backend:  http://localhost:8001', 'green');
        log('📚 API Docs: http://localhost:8001/docs', 'green');
        console.log('');
        log('Press Ctrl+C to stop both servers', 'yellow');
        console.log('');
        
        // Handle graceful shutdown
        process.on('SIGINT', () => {
            log('Shutting down servers...', 'yellow');
            backend.kill();
            frontend.kill();
            process.exit(0);
        });
        
        // Keep process alive
        await new Promise(() => {});
        
    } catch (error) {
        log(`ERROR: ${error.message}`, 'red');
        process.exit(1);
    }
}

main();
