"""Write the index pages of ``repo`` and ``repo_dev`` from the templates in ``addon``.

Kodi reads the two pages to find the zip of the repository addon, so each page must offer the latest zip of its channel.
Name, size and date of the zip come from the last commit, not from the disk: the preview works even when a sparse checkout
leaves ``repo`` and ``repo_dev`` out of the working copy.
"""

import argparse
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = "addon"
INDEX_HTML = "index.html"
PREVIEW_DIR = "preview"
# Everything the two pages load or link to, copied next to them in the preview
PREVIEW_ASSETS = ("addon", "css", "images", "favicon.svg", INDEX_HTML)
# Folder of each channel -> id of the repository addon it offers
CHANNELS = {"repo": "repository.wltv", "repo_dev": "repository.wltv.dev"}
PLACEHOLDER = re.compile(r"@([A-Z_]+)@")


class RenderError(Exception):
    """A problem that stops the script before it writes any page."""


@dataclass(frozen=True)
class RepositoryZip:
    """The zip of a repository addon, as committed in the folder of its channel."""

    name: str
    version: str
    size: int
    published: date

    def placeholders(self) -> Dict[str, str]:
        """Return the value of every placeholder a template can use."""
        return {
            "ZIP_NAME": self.name,
            "ZIP_VERSION": self.version,
            "ZIP_SIZE": f"{self.size / 1024:.2f} KiB",
            "ZIP_DATE": self.published.strftime("%d/%m/%Y"),
            "ZIP_DATE_ISO": self.published.isoformat(),
        }


def run_git(root: Path, *arguments: str) -> str:
    """Run a git command in the site folder and return its output."""
    try:
        result = subprocess.run(["git", *arguments], cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", check=False)
    except OSError as error:
        raise RenderError(f"Cannot run git: {error}") from error
    if result.returncode != 0:
        raise RenderError(f"git {arguments[0]} failed: {result.stderr.strip()}")
    return result.stdout


def find_latest_zip(root: Path, channel: str) -> RepositoryZip:
    """Find the repository zip with the highest version among the committed files of a channel."""
    addon_id = CHANNELS[channel]
    pattern = re.compile(re.escape(addon_id) + r"-(\d+(?:\.\d+)*)\.zip")
    found: List[Tuple[Tuple[int, ...], str, int]] = []
    # Every line is "<mode> <type> <object> <size>\t<path>"; the final slash lists the content of the folder
    for line in run_git(root, "ls-tree", "-l", "HEAD", f"{channel}/").splitlines():
        details, path = line.split("\t", 1)
        match = pattern.fullmatch(path.rsplit("/", 1)[-1])
        if match:
            found.append((tuple(int(part) for part in match.group(1).split(".")), match.group(1), int(details.split()[3])))
    if not found:
        raise RenderError(f"No {addon_id}-<version>.zip committed in {channel}/")

    _, version, size = max(found)
    name = f"{addon_id}-{version}.zip"
    # The day in the local time zone: the addon workflows commit in UTC, a day behind Italy around midnight
    published = run_git(root, "log", "-1", "--format=%cd", "--date=short-local", "HEAD", "--", f"{channel}/{name}").strip()
    return RepositoryZip(name, version, size, date.fromisoformat(published))


def render(template: str, repository_zip: RepositoryZip) -> str:
    """Replace the placeholders of a template with the data of a repository zip."""
    values = repository_zip.placeholders()
    used = set(PLACEHOLDER.findall(template))
    unknown = sorted(used - values.keys())
    if unknown:
        raise RenderError(f"Unknown placeholders: {', '.join(unknown)}")
    if "ZIP_NAME" not in used:
        raise RenderError("The template does not use @ZIP_NAME@: Kodi would not find the zip")
    return PLACEHOLDER.sub(lambda match: values[match.group(1)], template)


def render_channels(root: Path) -> Dict[str, str]:
    """Render the index of every channel, without writing anything."""
    pages = {}
    for channel in CHANNELS:
        template = root / TEMPLATE_DIR / f"{channel}.index.template"
        try:
            pages[channel] = render(template.read_text(encoding="utf-8"), find_latest_zip(root, channel))
        except (OSError, RenderError) as error:
            raise RenderError(f"{template.name}: {error}") from error
    return pages


def write_pages(folder: Path, pages: Dict[str, str]) -> None:
    """Write the index of every channel in its folder under the given one; the folders must exist."""
    missing = [channel for channel in pages if not (folder / channel).is_dir()]
    if missing:
        raise RenderError(f"Missing folders: {', '.join(missing)}. With a sparse checkout use --preview")
    for channel, page in pages.items():
        (folder / channel / INDEX_HTML).write_bytes(page.encode("utf-8"))
        print(f"Written {folder / channel / INDEX_HTML}")


def write_preview(root: Path, pages: Dict[str, str]) -> None:
    """Create again the preview folder with the pages and everything they load; the zips are not copied."""
    preview = root / PREVIEW_DIR
    if preview.exists():
        shutil.rmtree(str(preview))
    preview.mkdir()
    for asset in PREVIEW_ASSETS:
        source = root / asset
        if source.is_dir():
            shutil.copytree(str(source), str(preview / asset))
        else:
            shutil.copy2(str(source), str(preview / asset))
    for channel in pages:
        (preview / channel).mkdir()
    write_pages(preview, pages)


def main(arguments: Optional[List[str]] = None, root: Path = ROOT) -> int:
    """Run the command line and return its exit code."""
    parser = argparse.ArgumentParser(description="Write repo/index.html and repo_dev/index.html from the templates in addon/.")
    parser.add_argument("--preview", action="store_true", help=f"write the pages in {PREVIEW_DIR}/, ignored by git, instead of the site folders")
    options = parser.parse_args(arguments)
    try:
        pages = render_channels(root)
        (write_preview if options.preview else write_pages)(root, pages)
    except (OSError, RenderError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
