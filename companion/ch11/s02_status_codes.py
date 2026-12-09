"""Every response comes with a status code."""

import requests

urls = [
    "https://openlibrary.org/search.json?q=dune&limit=1",
    "https://openlibrary.org/no-such-page.json",
]

for url in urls:
    response = requests.get(url, timeout=30)
    print(response.status_code, response.reason, url)
