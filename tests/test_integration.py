import requests
import time

def run_tests():
    print("Starting integration tests...")
    url = "http://localhost:8000/"
    
    # Проверка доступности сайта
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print("Status Code Check: PASSED")
        else:
            print(f"Status Code Check: FAILED ({response.status_code})")
            exit(1)
    except Exception as e:
        print(f"Connection Check: FAILED ({e})")
        exit(1)

    # Проверка работы счетчика (БД + Redis)
    try:
        visit_url = "http://localhost:8000/visit/ci_user"
        res = requests.get(visit_url, timeout=5)
        data = res.json()
        if "visits" in data and data["visits"] >= 1:
            print(f"Counter Logic Check: PASSED (Visits: {data['visits']})")
        else:
            print("Counter Logic Check: FAILED")
            exit(1)
    except Exception as e:
        print(f"API Test Check: FAILED ({e})")
        exit(1)

    print("ALL INTEGRATION TESTS PASSED!")

if __name__ == "__main__":
    run_tests()