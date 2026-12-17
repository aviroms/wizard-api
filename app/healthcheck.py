"""Check only the local API, independently of Wizard and configured proxies."""
import http.client
import json


def main() -> int:
    connection = http.client.HTTPConnection("127.0.0.1", 8000, timeout=2)
    try:
        connection.request("GET", "/health")
        response = connection.getresponse()
        return int(response.status != 200 or json.loads(response.read()) != {"status": "ok"})
    except (OSError, ValueError, http.client.HTTPException):
        return 1
    finally:
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
