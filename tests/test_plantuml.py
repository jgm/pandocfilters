import builtins
import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_plantuml_module():
    module_path = REPO_ROOT / "examples" / "plantuml.py"
    spec = importlib.util.spec_from_file_location("plantuml_example", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_plantuml_writes_utf8_under_non_utf8_default_encoding(tmp_path, monkeypatch):
    plantuml = _load_plantuml_module()
    monkeypatch.delenv("PANDOCFILTER_CLEANUP", raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plantuml, "call", lambda *args, **kwargs: 0)

    real_open = builtins.open

    def open_ascii_default(file, mode="r", *args, **kwargs):
        if "b" not in mode and "encoding" not in kwargs and len(args) < 2:
            kwargs["encoding"] = "ascii"
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", open_ascii_default)

    unicode_diagram = "Alice -> Bob: \u03b1 \u2192 \u03b2"
    result = plantuml.plantuml(
        "CodeBlock",
        [["", ["plantuml"], []], unicode_diagram],
        "html",
        {},
    )

    assert result["t"] == "Para"
    uml_files = list((tmp_path / "plantuml-images").glob("*.uml"))
    assert len(uml_files) == 1
    assert uml_files[0].read_text(encoding="utf-8") == (
        "@startuml\n" + unicode_diagram + "\n@enduml\n"
    )
