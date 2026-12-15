"""Tests for importing ETAS MDA XML layouts."""

from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from api.layouts import MDA_LAYOUT_EXTENSIONS, layouts_bp  # noqa: E402
from mda.layout_import import parse_mda_xda_layout  # noqa: E402


_XDA = r"""<?xml version="1.0" encoding="utf-8"?>
<CONFIGURATION>
  <WINDOWS>
    <OSZI>
      <WindowTitle>Charge overview</WindowTitle>
      <AXIS>
        <CHANNEL>
          <Channelname>Signal B\XETK:HEVC</Channelname><StripID>11</StripID>
          <Color>66051</Color><LineWidth>2.5</LineWidth><SignalIndex>2</SignalIndex>
        </CHANNEL>
        <CHANNEL>
          <Channelname>Signal A</Channelname><StripID>11</StripID>
          <Color>16711680</Color><LineWidth>1</LineWidth><SignalIndex>1</SignalIndex>
        </CHANNEL>
        <CHANNEL>
          <Channelname>Signal C</Channelname><StripID>4</StripID>
          <SignalIndex>3</SignalIndex>
        </CHANNEL>
      </AXIS>
    </OSZI>
    <OSZI>
      <AXIS>
        <CHANNEL>
          <Channelname>Signal D</Channelname><StripID>8</StripID>
        </CHANNEL>
      </AXIS>
    </OSZI>
  </WINDOWS>
</CONFIGURATION>
"""


def test_parse_xda_groups_strips_and_preserves_signal_style() -> None:
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "layout.xda"
        path.write_text(_XDA, encoding="utf-8")
        layout = parse_mda_xda_layout(str(path))

    assert [tab["name"] for tab in layout["tabs"]] == ["Charge overview", "Oscilloscope 2"]
    plots = layout["tabs"][0]["plots"]
    assert len(plots) == 2
    assert [signal["name"] for signal in plots[0]["signals"]] == ["Signal A", "Signal B"]
    assert plots[0]["signals"][0]["style"]["color"] == "#ff0000"
    assert plots[0]["signals"][1]["style"]["color"] == "#010203"
    assert plots[0]["signals"][1]["style"]["width"] == 2.5
    assert [signal["name"] for signal in plots[1]["signals"]] == ["Signal C"]


def test_xda_is_enabled_and_import_endpoint_returns_standard_layout() -> None:
    assert ".xda" in MDA_LAYOUT_EXTENSIONS
    app = Flask(__name__)
    app.register_blueprint(layouts_bp)

    response = app.test_client().post(
        "/api/layouts/import-mda",
        data={"file": (BytesIO(_XDA.encode("utf-8")), "layout.xda")},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["success"] is True
    assert body["stats"] == {"tabs": 2, "plots": 3, "signals": 4}
    assert body["layout"]["tabs"][0]["name"] == "Charge overview"


def test_xda_removes_source_independently_of_its_name() -> None:
    for channel_name in (
        r"Signal B\XETK:HEVC",
        r"Signal B\CCP:ECU",
        r"Signal B\OtherSource",
        "Signal B",
    ):
        xml = _XDA.replace(r"Signal B\XETK:HEVC", channel_name)
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "layout.xda"
            path.write_text(xml, encoding="utf-8")
            layout = parse_mda_xda_layout(str(path))
        signals = layout["tabs"][0]["plots"][0]["signals"]
        assert [signal["name"] for signal in signals] == ["Signal A", "Signal B"], channel_name


def test_parse_xda_rejects_non_mda_xml() -> None:
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "invalid.xda"
        path.write_text("<OTHER />", encoding="utf-8")
        try:
            parse_mda_xda_layout(str(path))
        except ValueError as exc:
            assert "configuration MDA" in str(exc)
        else:
            raise AssertionError("Expected invalid XDA to be rejected")


if __name__ == "__main__":
    for name, func in list(globals().items()):
        if name.startswith("test_") and callable(func):
            func()
    print("OK")
