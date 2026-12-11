import sqlite3

from mda.layout_import import _relation, _relation_map


def _cursor() -> sqlite3.Cursor:
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute('CREATE TABLE "Rel" (Source BLOB, Target BLOB)')
    cur.executemany('INSERT INTO "Rel" VALUES (?, ?)', [(b"a", b"x"), (b"a", b"y"), (b"b", b"z")])
    return cur


def test_relation_returns_source_target_pairs():
    assert _relation(_cursor(), "Rel") == [(b"a", b"x"), (b"a", b"y"), (b"b", b"z")]


def test_relation_missing_table_is_empty():
    assert _relation(_cursor(), "Absent") == []


def test_relation_map_keeps_insertion_order():
    assert _relation_map(_cursor(), "Rel") == {b"a": [b"x", b"y"], b"b": [b"z"]}
