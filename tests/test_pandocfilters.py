import json

import pytest

from pandocfilters import Table, applyJSONFilters


def test_table_accepts_six_arguments():
    attr = ["tbl-id", [], []]
    caption = [None, []]
    colspecs = [[{"t": "AlignDefault"}, {"t": "ColWidthDefault"}]]
    thead = [["", [], []], []]
    tbodies = []
    tfoot = [["", [], []], []]

    result = Table(attr, caption, colspecs, thead, tbodies, tfoot)

    assert result == {
        "t": "Table",
        "c": [attr, caption, colspecs, thead, tbodies, tfoot],
    }


def test_table_rejects_five_arguments():
    with pytest.raises(ValueError, match="Table expects 6 arguments, but given 5"):
        Table([], [], [], [], [])


def test_table_roundtrip_via_apply_json_filters():
    table_content = [
        ["", [], []],
        [None, []],
        [],
        [["", [], []], []],
        [],
        [["", [], []], []],
    ]
    doc = {
        "pandoc-api-version": [1, 22, 2],
        "meta": {},
        "blocks": [{"t": "Table", "c": table_content}],
    }

    def rebuild_table(key, value, format, meta):
        if key == "Table":
            return Table(*value)
        return None

    output = json.loads(applyJSONFilters([rebuild_table], json.dumps(doc)))
    assert output["blocks"] == [{"t": "Table", "c": table_content}]
