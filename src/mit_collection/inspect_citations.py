
from pathlib import Path
from bs4 import BeautifulSoup

cases = [
    ("6.100l-fall-2022", "John Guttag"),
    ("18.100a-fall-2012", "Notes on the table below"),
]

for course_id, term in cases:
    path = Path("data/raw/mit_pages") / f"{course_id}.html"

    soup = BeautifulSoup(path.read_bytes(), "html.parser")
    article = soup.select_one("article.content")

    print("\n" + "=" * 70)
    print("COURSE:", course_id)

    matches = article.find_all(
        string=lambda x: x and term.lower() in x.lower()
    )

    for match in matches:
        container = match.find_parent(["p", "li", "td", "tr"])

        if container is None:
            container = match.parent

        print("CONTAINER:", container.name)
        print(container.prettify()[:10000])
