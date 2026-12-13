
import subprocess
import sys
import time
import signal

processes = []

def stop_processes():
    print("\nStopping Sanad services...")

    for process in processes:
        if process.poll() is None:
            process.terminate()

    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

try:
    print("Starting Sanad FastAPI Backend...")

    api = subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--host", "127.0.0.1",
        "--port", "8000"
    ])
    processes.append(api)

    time.sleep(3)

    if api.poll() is not None:
        raise RuntimeError("FastAPI failed to start.")

    print("Starting Sanad Streamlit Frontend...")

    frontend = subprocess.Popen([
        sys.executable, "-m", "streamlit",
        "run", "frontend/main.py"
    ])
    processes.append(frontend)

    print("\nSanad is running!")
    print("API: http://127.0.0.1:8000/docs")
    print("Frontend: http://localhost:8501")
    print("\nPress CTRL+C to stop all services.")

    while True:
        for process in processes:
            if process.poll() is not None:
                raise RuntimeError(
                    "One of Sanad services stopped unexpectedly."
                )
        time.sleep(1)

except KeyboardInterrupt:
    pass

except RuntimeError as error:
    print(f"\nError: {error}")

finally:
    stop_processes()
