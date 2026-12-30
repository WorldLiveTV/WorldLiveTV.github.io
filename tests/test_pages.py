"""Tests of the pages written by hand: the menu is the same everywhere and every local address leads to something."""

import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SITE_URL = "https://worldlivetv.github.io/"
# Folders written by the Actions, which a sparse checkout leaves out of the working copy
CHANNELS = ("repo", "repo_dev")
# Page or template -> folder from which the browser reads its addresses
PAGES = {
    "index.html": "",
    "addon/wltv2.html": "addon",
    "addon/favourites-manager.html": "addon",
    "guida/index.html": "guida",
    "addon/repo.index.template": "repo",
    "addon/repo_dev.index.template": "repo_dev",
}
# The home has a menu of its own, the guide has none: it is opened from a link on Telegram
WITHOUT_MENU = ("index.html", "guida/index.html")
MENU = [
    ("", "Home"),
    ("addon/wltv2.html", "World Live TV 2"),
    ("addon/favourites-manager.html", "Favourites Manager"),
    ("repo", "Repository stabile"),
    ("repo_dev", "Repository beta"),
    ("https://t.me/worldlivetv", "Telegram"),
]


class PageReader(HTMLParser):
    """Collect the addresses, the ids and the menu of a page."""

    def __init__(self):
        """Start with an empty page."""
        super().__init__()
        self.addresses = []
        self.ids = set()
        self.menu = []
        self.images_without_text = []
        self._in_menu = False
        self._menu_link = None

    def handle_starttag(self, tag, attrs):
        """Read the attributes of an element."""
        values = dict(attrs)
        self.addresses += [values[name] for name in ("href", "src") if name in values]
        if values.get("property") in ("og:url", "og:image"):
            self.addresses.append(values["content"])
        if "id" in values:
            self.ids.add(values["id"])
        if tag == "img" and "alt" not in values:
            self.images_without_text.append(values.get("src"))
        if tag == "nav":
            self._in_menu = True
        elif tag == "a" and self._in_menu:
            self._menu_link = values["href"]

    def handle_endtag(self, tag):
        """Note the end of the menu."""
        if tag == "nav":
            self._in_menu = False
        elif tag == "a":
            self._menu_link = None

    def handle_data(self, data):
        """Read the text of a link of the menu."""
        if self._menu_link is not None:
            self.menu.append((self._menu_link, data))


def read(page):
    """Parse a page of the site."""
    reader = PageReader()
    reader.feed((SITE / page).read_text(encoding="utf-8"))
    return reader


def resolve(folder, address):
    """Return an address of the site as a path from its root; the addresses of other sites do not change."""
    if address.startswith(SITE_URL):
        folder, address = "", address[len(SITE_URL):]
    if address.startswith("https://"):
        return address
    return (SITE / folder / address).resolve().relative_to(SITE).as_posix().rstrip(".")


class PagesTests(unittest.TestCase):
    """Read the real pages and templates of the site."""

    def test_local_addresses_exist(self):
        """Every local link, image and style leads to a file of the site, to a channel or to a part of the same page."""
        for page, folder in PAGES.items():
            reader = read(page)
            for address in reader.addresses:
                with self.subTest(page=page, address=address):
                    if address.startswith("#"):
                        self.assertIn(address[1:], reader.ids)
                    elif "@" not in address:
                        path = resolve(folder, address)
                        self.assertTrue(path.startswith("https://") or path in CHANNELS or (SITE / path).exists(), path)

    def test_menu_is_the_same(self):
        """The presentations have the whole menu, the page of a channel all but itself."""
        for page, folder in PAGES.items():
            if page in WITHOUT_MENU:
                continue
            with self.subTest(page):
                menu = [(resolve(folder, address), text) for address, text in read(page).menu]
                self.assertEqual(menu, [entry for entry in MENU if entry[0] != folder])

    def test_images_have_a_text(self):
        """Every image has an alternative text, empty when it is only a decoration."""
        for page in PAGES:
            with self.subTest(page):
                self.assertEqual(read(page).images_without_text, [])


if __name__ == "__main__":
    unittest.main()
