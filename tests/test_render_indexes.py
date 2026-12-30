"""Tests of tools/render_indexes.py: every test works on a small copy of the site in a temporary git repository."""

import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SITE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SITE / "tools"))

import render_indexes  # noqa: E402

OLD_PAGE = "old page"
STABLE_ZIP = "repo/repository.wltv-1.0.3.zip"
BETA_ZIP = "repo_dev/repository.wltv.dev-1.2.1.zip"


class RenderIndexesTests(unittest.TestCase):
    """Render the real templates against invented zips."""

    def setUp(self):
        """Create a site with the real templates, one zip for each channel and two old index pages."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.git("init", "--quiet")
        shutil.copytree(str(SITE / "addon"), str(self.root / "addon"))
        for name in ("css/site.css", "images/wltv.png", "favicon.svg", "index.html", "repo/index.html", "repo_dev/index.html"):
            self.write(name, OLD_PAGE)
        self.write(STABLE_ZIP, "x" * 2048)
        self.write(BETA_ZIP, "x" * 1536)
        self.commit("2026-12-24T10:00:00+01:00")

    def git(self, *arguments, **environment):
        """Run git in the temporary site, without the configuration of the user."""
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
        subprocess.run(["git", *identity, *arguments], cwd=str(self.root), env={**os.environ, **environment}, check=True, stdout=subprocess.DEVNULL)

    def write(self, name, content):
        """Write a text file of the temporary site."""
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def commit(self, when):
        """Commit every change with the given date."""
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", "Test", GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)

    def run_script(self, *arguments):
        """Run the script on the temporary site and return its exit code and its errors."""
        errors = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            code = render_indexes.main(list(arguments), self.root)
        return code, errors.getvalue()

    def page(self, name):
        """Read a page of the temporary site."""
        return (self.root / name).read_text(encoding="utf-8")

    def assert_nothing_written(self):
        """Check that both index pages are still the old ones."""
        self.assertEqual([self.page("repo/index.html"), self.page("repo_dev/index.html")], [OLD_PAGE, OLD_PAGE])

    def test_pages_offer_the_zip_of_their_channel(self):
        """Each page shows name, version, size and date of its zip, with no placeholder left."""
        self.assertEqual(self.run_script(), (0, ""))
        for name, zip_name, version, size in (
            ("repo/index.html", "repository.wltv-1.0.3.zip", "1.0.3", "2.00 KiB"),
            ("repo_dev/index.html", "repository.wltv.dev-1.2.1.zip", "1.2.1", "1.50 KiB"),
        ):
            with self.subTest(name):
                page = self.page(name)
                for text in (f">{version}</td>", f">{size}</td>", '<time datetime="2026-12-24 00:00">24/12/2026</time>'):
                    self.assertIn(text, page)
                self.assertIsNone(render_indexes.PLACEHOLDER.search(page))
                self.assertEqual(re.findall(r'<a href="([^"]*\.zip)">([^<]*)</a>', page), [(zip_name, zip_name)])

    def test_pages_can_be_read_by_kodi(self):
        """The zip is the only link with a text equal to its address, inside a table row, and no comment has a link."""
        self.run_script()
        for name in ("repo/index.html", "repo_dev/index.html"):
            with self.subTest(name):
                page = self.page(name)
                files = [link for link, text in re.findall(r'<a href="([^"]*)"[^>]*>\s*(.*?)\s*</a>', page) if link == text]
                self.assertEqual(len(files), 1)
                self.assertRegex(page, rf'<tr>\s*<td><a href="{re.escape(files[0])}">')
                self.assertNotRegex("".join(re.findall(r"<!--.*?-->", page, re.DOTALL)), r"<a\b")

    def test_highest_version_wins(self):
        """Versions are compared as numbers, whatever the order of the commits."""
        self.write("repo_dev/repository.wltv.dev-1.10.0.zip", "new")
        self.commit("2026-12-26T10:00:00+01:00")
        self.write("repo_dev/repository.wltv.dev-1.9.0.zip", "old")
        self.commit("2026-12-27T10:00:00+01:00")
        self.assertEqual(self.run_script()[0], 0)
        self.assertIn('href="repository.wltv.dev-1.10.0.zip"', self.page("repo_dev/index.html"))
        self.assertIn(">26/12/2026<", self.page("repo_dev/index.html"))

    def test_date_is_that_of_the_zip(self):
        """A later commit on other files does not change the date of the zip."""
        self.write("repo_dev/addons.xml", "<addons/>")
        self.commit("2026-12-28T10:00:00+01:00")
        self.run_script()
        self.assertIn(">24/12/2026<", self.page("repo_dev/index.html"))

    def test_date_is_in_the_local_time_zone(self):
        """A zip committed in UTC late in the evening has the date of the next day one hour further east."""
        self.write("repo_dev/repository.wltv.dev-1.3.0.zip", "x")
        self.commit("2026-12-29T23:30:00+00:00")
        for time_zone, expected in (("XXX-1", "30/12/2026"), ("UTC0", "29/12/2026")):
            with self.subTest(time_zone), mock.patch.dict(os.environ, {"TZ": time_zone}):
                self.run_script()
                self.assertIn(f">{expected}<", self.page("repo_dev/index.html"))

    def test_other_files_are_ignored(self):
        """Checksums, zips of the other channel, zips in subfolders and files not committed are not offered."""
        for name in ("repository.wltv.dev-9.0.0.zip.md5", "repository.wltv-9.0.0.zip", "repository.wltv.dev/repository.wltv.dev-9.0.0.zip"):
            self.write(f"repo_dev/{name}", "x")
        self.commit("2026-12-28T10:00:00+01:00")
        self.write("repo_dev/repository.wltv.dev-9.0.0.zip", "x")
        self.run_script()
        self.assertIn('href="repository.wltv.dev-1.2.1.zip"', self.page("repo_dev/index.html"))

    def test_missing_zip_stops_before_writing(self):
        """Without the zip of one channel neither page is written."""
        (self.root / BETA_ZIP).unlink()
        self.commit("2026-12-28T10:00:00+01:00")
        code, errors = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("No repository.wltv.dev-<version>.zip committed in repo_dev/", errors)
        self.assert_nothing_written()

    def test_wrong_template_stops_before_writing(self):
        """An unknown placeholder, a template without the zip or no template at all stop the script."""
        template = self.root / "addon" / "repo_dev.index.template"
        for content, message in (("@ZIP_NAME@ @ZIP_COLOR@", "Unknown placeholders: ZIP_COLOR"), ("no zip", "does not use @ZIP_NAME@"), (None, "repo_dev.index.template")):
            with self.subTest(message):
                if content is None:
                    template.unlink()
                else:
                    template.write_text(content, encoding="utf-8")
                code, errors = self.run_script()
                self.assertEqual(code, 1)
                self.assertIn(message, errors)
                self.assert_nothing_written()

    def test_preview_works_without_the_channel_folders(self):
        """With a sparse checkout the preview is complete, and is made again from scratch at every run."""
        self.git("sparse-checkout", "set", "--no-cone", "/*", "!/repo/", "!/repo_dev/")
        self.assertFalse((self.root / "repo_dev").exists())
        self.write("preview/old.html", OLD_PAGE)
        self.assertEqual(self.run_script("--preview"), (0, ""))
        self.assertIn('href="repository.wltv.dev-1.2.1.zip"', self.page("preview/repo_dev/index.html"))
        self.assertTrue((self.root / "preview" / "css" / "site.css").is_file())
        self.assertFalse((self.root / "preview" / "old.html").exists())
        self.assertFalse((self.root / "repo_dev").exists())

    def test_sparse_checkout_without_preview_stops(self):
        """The script never creates again the folders that the sparse checkout leaves out."""
        self.git("sparse-checkout", "set", "--no-cone", "/*", "!/repo/", "!/repo_dev/")
        code, errors = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("use --preview", errors)
        self.assertFalse((self.root / "repo").exists())


if __name__ == "__main__":
    unittest.main()
