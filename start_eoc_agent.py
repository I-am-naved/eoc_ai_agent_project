#!/usr/bin/env python3
"""
EOC AI Agent Startup Script
Starts both backend and frontend services
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

class EOCAgentStarter:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = True
        
    def start_backend(self):
        """Start the FastAPI backend"""
        print("🚀 Starting EOC AI Agent Backend...")
        try:
            # Change to backend directory
            backend_dir = Path(__file__).parent / "backend"
            if not backend_dir.exists():
                backend_dir = Path(__file__).parent
            
            self.backend_process = subprocess.Popen(
                [sys.executable, "main.py"],
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Monitor backend output
            def monitor_backend():
                for line in iter(self.backend_process.stdout.readline, ''):
                    if self.running:
                        print(f"[BACKEND] {line.strip()}")
                    else:
                        break
            
            threading.Thread(target=monitor_backend, daemon=True).start()
            
            # Wait a moment for backend to start
            time.sleep(3)
            
            if self.backend_process.poll() is None:
                print("✅ Backend started successfully on http://localhost:8000")
                return True
            else:
                print("❌ Backend failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Error starting backend: {e}")
            return False
    
    def start_frontend(self):
        """Start the React frontend"""
        print("🎨 Starting EOC AI Agent Frontend...")
        try:
            frontend_dir = Path(__file__).parent / "frontend"
            if not frontend_dir.exists():
                print("❌ Frontend directory not found")
                return False
            
            # Check if node_modules exists
            if not (frontend_dir / "node_modules").exists():
                print("📦 Installing frontend dependencies...")
                install_process = subprocess.run(
                    ["npm", "install"],
                    cwd=frontend_dir,
                    capture_output=True,
                    text=True
                )
                if install_process.returncode != 0:
                    print(f"❌ Failed to install frontend dependencies: {install_process.stderr}")
                    return False
            
            self.frontend_process = subprocess.Popen(
                ["npm", "start"],
                cwd=frontend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Monitor frontend output
            def monitor_frontend():
                for line in iter(self.frontend_process.stdout.readline, ''):
                    if self.running:
                        print(f"[FRONTEND] {line.strip()}")
                    else:
                        break
            
            threading.Thread(target=monitor_frontend, daemon=True).start()
            
            # Wait a moment for frontend to start
            time.sleep(5)
            
            if self.frontend_process.poll() is None:
                print("✅ Frontend started successfully on http://localhost:3000")
                return True
            else:
                print("❌ Frontend failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Error starting frontend: {e}")
            return False
    
    def stop_services(self):
        """Stop all services"""
        print("\n🛑 Stopping EOC AI Agent services...")
        self.running = False
        
        if self.backend_process:
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
                print("✅ Backend stopped")
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
                print("⚠️  Backend force stopped")
        
        if self.frontend_process:
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
                print("✅ Frontend stopped")
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
                print("⚠️  Frontend force stopped")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n🛑 Received signal {signum}, shutting down...")
        self.stop_services()
        sys.exit(0)
    
    def run(self):
        """Run the EOC AI Agent"""
        print("🛡️  EOC AI Agent - Emergency Operations Centre Assistant")
        print("=" * 60)
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Check if we're in the right directory
        if not Path("requirements.txt").exists():
            print("❌ Please run this script from the EOC AI Agent root directory")
            sys.exit(1)
        
        # Start backend
        if not self.start_backend():
            print("❌ Failed to start backend. Exiting.")
            sys.exit(1)
        
        # Start frontend
        if not self.start_frontend():
            print("❌ Failed to start frontend. Exiting.")
            self.stop_services()
            sys.exit(1)
        
        print("\n" + "=" * 60)
        print("🎉 EOC AI Agent is running!")
        print("\n📱 Access the application:")
        print("   Frontend: http://localhost:3000")
        print("   Backend API: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")
        print("\n🛑 Press Ctrl+C to stop all services")
        print("=" * 60)
        
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.signal_handler(signal.SIGINT, None)

def main():
    """Main entry point"""
    starter = EOCAgentStarter()
    starter.run()

if __name__ == "__main__":
    main()
