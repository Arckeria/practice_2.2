import http.client
import ssl
from urllib.parse import urlparse


def check_website(url):
    parsed = urlparse(url)

    try:
        if parsed.scheme == 'https':
            context = ssl._create_unverified_context()
            conn = http.client.HTTPSConnection(parsed.hostname, context=context, timeout=10)
        else:
            conn = http.client.HTTPConnection(parsed.hostname, timeout=10)

        path = parsed.path if parsed.path else '/'
        conn.request('GET', path)
        resp = conn.getresponse()

        status = resp.status
        if status == 200:
            avail = "доступен"
        elif status == 404:
            avail = "не найден"
        elif status == 403:
            avail = "вход запрещен"
        elif status == 500:
            avail = "ошибка сервера"
        else:
            avail = f"код {status}"

        return avail, status

    except Exception:
        return "не доступен", "error"


urls = [
    "https://github.com/",
    "https://www.binance.com/en",
    "https://tomtit.tomsk.ru/",
    "https://jsonplaceholder.typicode.com/",
    "https://moodle.tomtit-tomsk.ru/"
]

print("URL – доступность – код ответа")
print("-" * 60)

for url in urls:
    availability, code = check_website(url)
    print(f"{url} – {availability} – {code}")