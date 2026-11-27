
import csv
import time
from urllib.parse import urlparse

import requests

USER_AGENT = (
    "LibraryBookMetadataProject/1.0 "
    "(Educational research; contact: mohamedeissa651@gmail.com)"
)

REGISTRY = "data/course_sources.csv"


def main():
    with open(REGISTRY, encoding="utf-8-sig", newline="") as file:
        courses = list(csv.DictReader(file))

    hosts = sorted({
        urlparse(course["source_url"]).netloc
        for course in courses
    })

    headers = {"User-Agent": USER_AGENT}

    for index, host in enumerate(hosts):
        if index > 0:
            time.sleep(1)

        url = f"https://{host}/robots.txt"

        print(f"\nHOST: {host}")
        print(f"URL: {url}")

        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=20
            )

            print("Status:", response.status_code)
            print(response.text)

        except requests.RequestException as error:
            print("Request failed:", error)


if __name__ == "__main__":
    main()
