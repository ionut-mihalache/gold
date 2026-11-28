"""Tests for validation, generation and marker-based synchronization.

They build the AST directly, so they run without the ANTLR runtime:
    python3 -m unittest discover -s unit_tests -t . -v
"""
import io
import os
import tempfile
import unittest

import pipeline
from classes.BodyNode import BodyNode
from classes.ConstDefinitionNode import ConstDefinitionNode
from classes.DescriptionBlockNode import DescriptionBlockNode
from classes.DescriptionNode import DescriptionNode
from classes.FileNode import FileNode
from classes.FilesNode import FilesNode
from classes.HeaderNode import HeaderNode
from classes.LanguageNode import LanguageNode
from classes.TypeNode import TypeNode
from classes.TypesNode import TypesNode

PHP = ("<?php\nclass Roles\n{\n    // custom code\n"
       "    /* __BEGIN_GOLD__(user_roles) */\n    /* __END_GOLD__(user_roles) */\n"
       "    public function isAdmin(): bool { return true; }\n}\n")
JS = ("import x from './x';\n// __BEGIN_GOLD__(user_roles)\n// __END_GOLD__(user_roles)\n"
      "export function f() {}\n")
CONSTS = [("public_const", "ADMIN", "'admin'"),
          ("public_const", "EDITOR", "'editor'"),
          ("public_const", "MAX_SESSIONS", "5")]


def spec(files_by_lang, consts=CONSTS, name="user_roles", types=None):
    types = types or {"php": "public const", "js": "export const"}
    body = BodyNode([ConstDefinitionNode(*c) for c in consts])
    langs = []
    for lang, files in files_by_lang.items():
        langs.append(LanguageNode(
            lang,
            FilesNode([FileNode(f, "__BEGIN_GOLD__", "__END_GOLD__") for f in files]),
            TypesNode([TypeNode("public_const", types[lang])]),
            body))
    return DescriptionNode([DescriptionBlockNode(name, HeaderNode(langs))])


class GoldTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def run_gold(self, root, check=False):
        out = io.StringIO()
        code = pipeline.run([root], check=check, out=lambda s: out.write(s + "\n"))
        return code, out.getvalue()

    # --- correct operation -------------------------------------------------
    def test_generates_php_and_js_preserving_outside_code(self):
        php, js = self.write("Roles.php", PHP), self.write("roles.js", JS)
        code, _ = self.run_gold(spec({"php": [php], "js": [js]}))
        self.assertEqual(code, 0)
        self.assertEqual(self.read(php), PHP.replace(
            "    /* __END_GOLD__(user_roles) */",
            "    public const ADMIN = 'admin';\n    public const EDITOR = 'editor';\n"
            "    public const MAX_SESSIONS = 5;\n    /* __END_GOLD__(user_roles) */"))
        self.assertEqual(self.read(js), JS.replace(
            "// __END_GOLD__(user_roles)",
            "export const ADMIN = 'admin';\nexport const EDITOR = 'editor';\n"
            "export const MAX_SESSIONS = 5;\n// __END_GOLD__(user_roles)"))

    def test_same_order_in_every_file(self):
        paths = [self.write(f"r{i}.js", JS) for i in range(4)]
        self.run_gold(spec({"js": paths}))
        contents = {self.read(p) for p in paths}
        self.assertEqual(len(contents), 1)

    def test_regeneration_is_idempotent_and_overwrites_manual_edits(self):
        js = self.write("roles.js", JS)
        self.run_gold(spec({"js": [js]}))
        first = self.read(js)
        self.write("roles.js", first.replace("'editor'", "'hacked'"))
        self.run_gold(spec({"js": [js]}))
        self.assertEqual(self.read(js), first)
        code, _ = self.run_gold(spec({"js": [js]}))
        self.assertEqual(code, 0)
        self.assertEqual(self.read(js), first)

    def test_several_regions_of_same_description_in_one_file(self):
        js = self.write("roles.js", JS + "  // __BEGIN_GOLD__(user_roles)\n  // __END_GOLD__(user_roles)\n")
        code, _ = self.run_gold(spec({"js": [js]}))
        self.assertEqual(code, 0)
        self.assertEqual(self.read(js).count("export const ADMIN"), 2)
        self.assertIn("  export const ADMIN", self.read(js))

    # --- --check mode for CI -----------------------------------------------
    def test_check_mode_reports_drift_without_writing(self):
        js = self.write("roles.js", JS)
        code, out = self.run_gold(spec({"js": [js]}), check=True)
        self.assertEqual(code, 2)
        self.assertIn("out of date", out)
        self.assertEqual(self.read(js), JS)
        self.run_gold(spec({"js": [js]}))
        code, _ = self.run_gold(spec({"js": [js]}), check=True)
        self.assertEqual(code, 0)

    # --- safe failure: nothing is written ------------------------------------
    def assert_rejected(self, root, *paths, contents=None):
        before = [self.read(p) for p in paths]
        code, out = self.run_gold(root)
        self.assertEqual(code, 1, out)
        self.assertIn("No file was modified", out)
        self.assertEqual([self.read(p) for p in paths], before)
        return out

    def test_missing_target_file(self):
        js = self.write("roles.js", JS)
        out = self.assert_rejected(spec({"js": [js, os.path.join(self.dir, "missing.js")]}), js)
        self.assertIn("does not exist", out)

    def test_undeclared_type(self):
        js = self.write("roles.js", JS)
        out = self.assert_rejected(spec({"js": [js]}, consts=[("unknown", "A", "1")]), js)
        self.assertIn("not declared", out)

    def test_duplicate_constant(self):
        js = self.write("roles.js", JS)
        self.assert_rejected(spec({"js": [js]}, consts=CONSTS + [CONSTS[0]]), js)

    def test_missing_end_marker(self):
        ok = self.write("ok.js", JS)
        bad = self.write("bad.js", "// __BEGIN_GOLD__(user_roles)\nconst x = 1;\n")
        self.assert_rejected(spec({"js": [ok, bad]}), ok, bad)

    def test_missing_region(self):
        js = self.write("roles.js", "const x = 1;\n")
        self.assert_rejected(spec({"js": [js]}), js)

    def test_stray_end_marker_after_valid_region(self):
        js = self.write("roles.js", JS + "// __END_GOLD__(user_roles)\n")
        self.assert_rejected(spec({"js": [js]}), js)

    def test_reversed_markers(self):
        js = self.write("roles.js", "// __END_GOLD__(user_roles)\n// __BEGIN_GOLD__(user_roles)\n")
        self.assert_rejected(spec({"js": [js]}), js)

    def test_nested_markers(self):
        js = self.write("roles.js", "// __BEGIN_GOLD__(user_roles)\n// __BEGIN_GOLD__(user_roles)\n"
                                    "// __END_GOLD__(user_roles)\n// __END_GOLD__(user_roles)\n")
        self.assert_rejected(spec({"js": [js]}), js)

    def test_marker_text_inside_string_literal_is_detected(self):
        # Markers are matched textually; a string containing marker text is
        # treated as a marker, so the file is rejected instead of corrupted.
        js = self.write("roles.js", JS + "const s = '__BEGIN_GOLD__(user_roles)';\n")
        self.assert_rejected(spec({"js": [js]}), js)

    def test_marker_of_other_description_is_ignored(self):
        js = self.write("roles.js", JS + "// __BEGIN_GOLD__(other)\n")
        code, _ = self.run_gold(spec({"js": [js]}))
        self.assertEqual(code, 0)
        self.assertIn("// __BEGIN_GOLD__(other)", self.read(js))


if __name__ == "__main__":
    unittest.main()
