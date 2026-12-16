import ast
import builtins
import runpy
import sys
import types
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SETUP_PATH = REPO_ROOT / "setup.py"


def test_setup_uses_setuptools_without_distutils(monkeypatch):
    captured = {}

    fake_setuptools = types.ModuleType("setuptools")

    def fake_setup(**kwargs):
        captured.update(kwargs)

    fake_setuptools.setup = fake_setup
    monkeypatch.setitem(sys.modules, "setuptools", fake_setuptools)
    monkeypatch.delitem(sys.modules, "distutils", raising=False)
    monkeypatch.delitem(sys.modules, "distutils.core", raising=False)

    real_import = builtins.__import__

    def no_distutils_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "distutils" or name.startswith("distutils."):
            raise ModuleNotFoundError("No module named 'distutils'")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", no_distutils_import)

    runpy.run_path(str(SETUP_PATH), run_name="__main__")

    assert captured["name"] == "pandocfilters"
    assert captured["py_modules"] == ["pandocfilters"]


def test_setup_has_no_distutils_imports():
    tree = ast.parse(SETUP_PATH.read_text(encoding="utf-8"))
    imported_modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported_modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_modules.add(node.module.split(".")[0])
    assert "distutils" not in imported_modules
