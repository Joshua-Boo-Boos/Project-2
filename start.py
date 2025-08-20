import os
import threading
import time

# Configuration
FRONTEND_PORT = 5173
BACKEND_PORT = 8000

def start_frontend():
    try:
        print(f"Starting frontend server on port {FRONTEND_PORT}...")
        # Fix: Use relative path from current directory
        os.chdir('.././frontend')
        os.system("npm run dev -- --host 192.168.1.210")
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")

def start_backend():
    try:
        print(f"Starting backend server on port {BACKEND_PORT}...")
        # Fix: Use relative path from current directory
        os.chdir('./backend')
        os.system("uvicorn backend:app --reload --host 192.168.1.210 --port 8000")
    except Exception as e:
        print(f"❌ Error starting backend: {e}")

def main():
    print("🚀 Starting Project 2 - AI-Powered Joke Application")
    print("=" * 50)
    
    # Start backend first
    try:
        backend_thread = threading.Thread(target=start_backend, args=[])
        backend_thread.start()
    except Exception as e:
        print(f'Exception occured while starting the frontend! Error: {e}')
        exit()
    
    # Give backend time to start
    time.sleep(7)
    print('')
    
    # Start frontend
    try:
        frontend_thread = threading.Thread(target=start_frontend, args=[])
        frontend_thread.start()
    except Exception as e:
        print(f'Exception occured while starting the frontend! Error: {e}')
        exit()

    time.sleep(3)
    
    print("\n" + "=" * 50)
    print("🎉 Both servers are running!")
    print(f"📱 Frontend: http://192.168.1.210:{FRONTEND_PORT}")
    print(f"🔧 Backend: http://192.168.1.210:{BACKEND_PORT}")
    print("\nPress Ctrl+C to stop all services")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down services...")
        exit()

if __name__ == "__main__":
    main()