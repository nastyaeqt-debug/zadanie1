import subprocess
import time
import requests
import sys

def run_test():
    print("--- Starting Failure Simulation Test ---")
    
    # 1. Проверяем, что приложение работает
    try:
        res = requests.get("http://localhost:8000/")
        print(f"Initial check: status {res.status_code}")
    except:
        print("Error: App is not running")
        return

    # 2. Останавливаем контейнер с БД
    print("Stopping DB container for 10 seconds...")
    subprocess.run(["docker", "stop", "counter-db"])
    
    # 3. Проверяем статус (должен быть сбой)
    time.sleep(2)
    try:
        res = requests.get("http://localhost:8000/health")
        print(f"Health check during failure: {res.status_code}")
    except:
        print("Health check failed as expected (DB is down)")

    # 4. Ждем остаток времени
    time.sleep(8)

    # 5. Запускаем БД обратно
    print("Starting DB container...")
    subprocess.run(["docker", "start", "counter-db"])

    # 6. Проверяем восстановление приложения
    print("Waiting for app to recover...")
    for i in range(15):
        time.sleep(2)
        try:
            res = requests.get("http://localhost:8000/health")
            if res.status_code == 200:
                print("SUCCESS: App recovered and connection restored!")
                return
        except:
            print(f"Waiting... ({i+1}/15)")
    
    print("FAILURE: App did not recover.")

if __name__ == "__main__":
    run_test() 