import unittest
import subprocess
from pathlib import Path
from docs_version import branding_issues, current_cli_issues, cli_issues, normalize, pinned_download_issues, repository_issues, review_issues, validate_page

class VersionTests(unittest.TestCase):
    def test_legacy_and_future_release(self):
        old = '<aside id="doc-side"><div class="side-kicker">OVERDRIVE / 0.26.0</div></aside><div class="crumb"><a href="index.html">Documentation</a> / <span>0.29</span></div><script src="../docs/docs.js?v=old"></script><p>Introduced in 0.27.1</p>'
        v = {"published": "0.30.0", "development": "0.31.0"}
        result = normalize(old, v)
        self.assertIn("TRIPOL / 0.30.0", result)
        self.assertIn('data-tripol-version="published">0.30.0', result)
        self.assertIn("Introduced in 0.27.1", result)
        self.assertEqual(validate_page(result), [])
        self.assertEqual(normalize(result, v), result)
        future = normalize(result, {"published":"0.31.0","development":"0.32.0"})
        self.assertIn("TRIPOL / 0.31.0", future)
        self.assertIn('data-tripol-version="published">0.31.0', future)
    def test_archive_sidebar_uses_current_release(self):
        old = '<aside id="doc-side"><div class="side-kicker">TRIPOL / 0.30.0</div></aside><div class="crumb">Docs / <span>0.30.0</span></div>'
        result = normalize(old, {"published":"0.30.0","development":"0.32.0"}, sidebar_release="0.32.0")
        self.assertIn("TRIPOL / 0.32.0", result)
        self.assertIn('data-tripol-version="published">0.30.0', result)
        self.assertEqual(validate_page(result), [])

    def test_development_and_release_link(self):
        source = '<strong data-tripol-version="development">0.31.0</strong><a data-tripol-release-link="docs/build.md" href="https://github.com/tripollang/Tripol/blob/v0.30.0/docs/build.md">build</a>'
        result = normalize(source, {"published":"0.31.0","development":"0.32.0"})
        self.assertIn(">0.32.0</strong>", result)
        self.assertIn("/blob/v0.31.0/docs/build.md", result)
    def test_learning_breadcrumb_is_not_replaced(self):
        source = '<div class="crumb"><a href="index.html">Documentation</a> / <a href="learn.html">Learn</a></div>'
        self.assertEqual(normalize(source, {"published":"0.30.0","development":"0.31.0"}), source)
    def test_missing_sidebar_fails(self):
        self.assertTrue(validate_page('<div class="crumb">Documentation</div>'))

    def test_release_review_and_download_pins(self):
        v = {"published":"0.31.0","development":"0.32.0"}
        self.assertTrue(review_issues('<article data-tripol-reviewed-release="0.30.0">', v))
        self.assertEqual(review_issues('<article data-tripol-reviewed-release="0.31.0">', v), [])
        self.assertTrue(pinned_download_issues('https://github.com/tripollang/Tripol/releases/download/v0.30.0/a.zip', v["published"]))
        self.assertEqual(pinned_download_issues('https://github.com/tripollang/Tripol/releases/download/v0.31.0/a.zip', v["published"]), [])

    def test_marked_cli_uses_the_right_version(self):
        self.assertEqual(cli_issues('<code data-tripol-cli="development">./tripc build --profile=fast</code>'), [])
        self.assertEqual(cli_issues('<code data-tripol-cli="published">tripol.exe build --profile turbo</code>'), [])
        self.assertEqual(len(cli_issues('<code data-tripol-cli="development">tripol build --profile nano</code>')), 2)
        self.assertTrue(cli_issues('<code data-tripol-cli="unknown">tripc build</code>'))

    def test_current_cli_uses_tripc_without_changing_namespace(self):
        self.assertTrue(current_cli_issues('<code>tripol run main.tri</code>'))
        self.assertTrue(current_cli_issues('<code>tripol.exe docs discord</code>'))
        self.assertEqual(current_cli_issues('<code>tripc run main.tri</code><code>import tripol.discord</code><code>tripol-net-run bot.exe</code>'), [])

    def test_current_cache_revision(self):
        source = '<script src="../docs/docs.js?v=old"></script>'
        self.assertIn("?v=docs-current-r2", normalize(source, {"published":"0.31.0","development":"0.31.0"}, "docs-current-r2"))

    def test_obsolete_branding_in_visible_content(self):
        self.assertTrue(branding_issues('<h2>Quantum syntax</h2>'))
        self.assertEqual(branding_issues('<h2 id="quantum-syntax">Functions</h2>'), [])

    def test_documentation_code_rendering(self):
        subprocess.run(['node', str(Path(__file__).with_name('test_docs_render.js'))], check=True)

    def test_advanced_learning_examples(self):
        subprocess.run(['node', str(Path(__file__).with_name('test_learn_examples.js'))], check=True, timeout=180)

    def test_repository_reference(self):
        self.assertEqual(repository_issues('https://github.com/tripollang/Tripol/releases/tag/v0.28.0'), [])
        self.assertTrue(repository_issues('https://api.github.com/repos/Tripollas/Tripol/releases'))

if __name__ == "__main__":
    unittest.main()
