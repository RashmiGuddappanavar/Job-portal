import requests
from bs4 import BeautifulSoup

s = requests.Session()
url = "http://127.0.0.1:8000/admin/login/?next=/admin/"
r = s.get(url, timeout=10)
print("GET status", r.status_code)
soup = BeautifulSoup(r.text, "html.parser")
csrf = soup.find("input", attrs={"name": "csrfmiddlewaretoken"})
print("csrf found", bool(csrf))
csrfval = csrf["value"] if csrf else ""
payload = {"csrfmiddlewaretoken": csrfval, "username": "abc@gmail.com", "password": "TempPass123!", "next": "/admin/"}
headers = {"Referer": url}
resp = s.post(url, data=payload, headers=headers, timeout=10, allow_redirects=False)
print("POST status", resp.status_code)
print("Location header:", resp.headers.get("Location"))
if resp.status_code in (301, 302) and resp.headers.get("Location"):
    r2 = s.get("http://127.0.0.1:8000" + resp.headers.get("Location"))
    print("After redirect status", r2.status_code)
    print("URL after redirect", r2.url)
    print("Contains /admin/", "/admin/" in r2.url)
else:
    print("Login likely failed; response length", len(resp.text))
print("Response snippet:\n", resp.text[:1000])
