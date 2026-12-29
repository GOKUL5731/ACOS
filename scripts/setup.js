#!/usr/bin/env node

const { exec } = require('child_process');
const path = require('path');
const fs = require('fs');

console.log('====================================');
console.log('ACOS - One-Time Setup');
console.log('====================================');
console.log('');

function runCommand(command, description) {
    return new Promise((resolve, reject) => {
        console.log(`Running: ${description}...`);
        const child = exec(command, (error, stdout, stderr) => {
            if (error) {
                console.error(`Error: ${error.message}`);
                reject(error);
                return;
            }
            if (stderr) {
                console.error(`Stderr: ${stderr}`);
            }
            console.log(`✓ ${description} completed`);
            resolve();
        });
    });
}

async function main() {
    try {
        // Create data directories
        console.log('Creating data directories...');
        const dirs = [
            path.join(__dirname, '..', 'data'),
            path.join(__dirname, '..', 'backend', 'data')
        ];
        
        dirs.forEach(dir => {
            if (!fs.existsSync(dir)) {
                fs.mkdirSync(dir, { recursive: true });
                console.log(`✓ Created ${dir}`);
            }
        });
        
        // Setup backend
        console.log('\n--- Backend Setup ---');
        process.chdir(path.join(__dirname, '..', 'backend'));
        
        const isWindows = process.platform === 'win32';
        const pythonCmd = isWindows ? 'python' : 'python3';
        
        // Create virtual environment
        await runCommand(
            `${pythonCmd} -m venv venv`,
            'Creating virtual environment'
        );
        
        // Install dependencies
        const pipCmd = isWindows ? 'venv\\Scripts\\pip' : 'venv/bin/pip';
        await runCommand(
            `${pipCmd} install -r requirements.txt`,
            'Installing Python dependencies'
        );
        
        // Setup frontend
        console.log('\n--- Frontend Setup ---');
        process.chdir(path.join(__dirname, '..', 'frontend'));
        
        await runCommand(
            'npm install',
            'Installing Node.js dependencies'
        );
        
        // Install root dependencies
        console.log('\n--- Root Dependencies ---');
        process.chdir(path.join(__dirname, '..'));
        
        await runCommand(
            'npm install',
            'Installing root dependencies'
        );
        
        console.log('\n====================================');
        console.log('Setup completed successfully!');
        console.log('====================================');
        console.log('\nYou can now start ACOS with:');
        console.log('  Windows: double-click quickstart.bat');
        console.log('  Cross-platform: npm start');
        console.log('  Manual: npm run dev');
        console.log('');
        
    } catch (error) {
        console.error('\nSetup failed:', error.message);
        process.exit(1);
    }
}

main();
