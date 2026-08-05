"""ID & util helpers tests."""
from __future__ import annotations

import pytest

from videoforge.utils.files import ensure_dir, human_size, safe_join
from videoforge.utils.ids import new_job_id, short_id, slugify
from videoforge.utils.media import aspect_ratio_of, validate_resolution
from videoforge.utils.validators import validate_filename, validate_prompt


def test_new_job_id_format() -> None:
    job_id = new_job_id()
    assert len(job_id) == 36
    assert job_id.count("-") == 4


def test_short_id() -> None:
    sid = short_id()
    assert sid.startswith("vf_")
    assert len(sid) == 11  # vf_ + 8 hex


def test_slugify() -> None:
    assert slugify("Hello World!") == "hello-world"
    assert slugify("中文 标题 测试") == "中文-标题-测试"
    assert len(slugify("a" * 200)) <= 64


def test_validate_prompt() -> None:
    assert validate_prompt("  hello  ") == "hello"
    with pytest.raises(ValueError):
        validate_prompt("   ")
    with pytest.raises(ValueError):
        validate_prompt("x" * 9000)


def test_validate_filename() -> None:
    assert validate_filename("photo.png") == "photo.png"
    with pytest.raises(ValueError):
        validate_filename("../etc/passwd")
    with pytest.raises(ValueError):
        validate_filename(".hidden")


def test_human_size() -> None:
    assert human_size(1024) == "1.0KB"
    assert human_size(1024 * 1024) == "1.0MB"
    assert human_size(None) == "-"


def test_safe_join(tmp_path) -> None:
    p = safe_join(tmp_path, "a", "b.txt")
    assert str(p).startswith(str(tmp_path))
    with pytest.raises(ValueError):
        safe_join(tmp_path, "..", "escape.txt")


def test_validate_resolution() -> None:
    assert validate_resolution(1280, 720) == (1280, 720)
    assert validate_resolution(640, 360) == (640, 360)
    # Unknown resolution clamps to nearest supported
    w, h = validate_resolution(1281, 721)
    assert (w, h) in [(1280, 720), (1920, 1080)]


def test_aspect_ratio() -> None:
    assert aspect_ratio_of(1280, 720) == "16:9"
    assert aspect_ratio_of(1080, 1080) == "1:1"
