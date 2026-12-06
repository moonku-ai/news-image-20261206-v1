#!/usr/bin/env python3
"""Tests for news-image-20261206 v1 (pure stdlib, no network)."""
import hashlib
import os
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main


def run(out):
    env = dict(os.environ)
    env["OUTPUT_PATH"] = out
    r = subprocess.run([sys.executable, "main.py"], cwd=os.path.dirname(
        os.path.abspath(__file__)), env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(out, "rb") as f:
        return f.read()


def test_deterministic_and_valid():
    a = run("/tmp/ni06-a.png")
    b = run("/tmp/ni06-b.png")
    assert a == b, "two runs must be byte-identical"
    assert len(a) <= 1048576, "must be <= 1 MiB, got %d" % len(a)
    assert a[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", a[16:24])
    assert (w, h) == (1024, 1024), (w, h)
    # PNG chunk CRCs must verify
    pos = 8
    while pos < len(a):
        ln = struct.unpack(">I", a[pos:pos + 4])[0]
        typ = a[pos + 4:pos + 8]
        data = a[pos + 8:pos + 8 + ln]
        crc = struct.unpack(">I", a[pos + 8 + ln:pos + 12 + ln])[0]
        import zlib
        assert zlib.crc32(typ + data) & 0xffffffff == crc, typ
        pos += 12 + ln
        if typ == b"IEND":
            break
    assert pos == len(a), "trailing bytes after IEND"
    print("deterministic, %d bytes, 1024x1024, PNG CRCs OK" % len(a))


def test_wrap_and_font():
    assert main.glyph("A") and main.glyph("z") and main.glyph("5")
    lines = main.wrap("one two three four", 2, 60)
    assert len(lines) >= 2
    assert main.TW("ABC", 2) == 3 * 12 - 2
    print("font + wrap OK")


def test_no_network_imports():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "main.py")).read()
    for bad in ("socket", "urllib", "requests", "http.client", "PIL", "numpy"):
        assert bad not in src, bad
    print("no network / third-party imports OK")


if __name__ == "__main__":
    test_deterministic_and_valid()
    test_wrap_and_font()
    test_no_network_imports()
    print("ALL TESTS PASSED")
