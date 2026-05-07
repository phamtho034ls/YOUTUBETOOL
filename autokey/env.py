"""
Nạp file ``.env`` từ **thư mục gốc project** (cha của package ``autokey``).

Streamlit / IDE đôi khi chạy với ``cwd`` không phải project root — ``load_dotenv()`` mặc định
không tìm thấy ``.env`` → ``OPENAI_API_KEY`` rỗng dù file đã tạo đúng chỗ.

``override=True``: file ``.env`` **ghi đè** biến đã có (trên Windows User/System env đôi khi có
``OPENAI_API_KEY=`` rỗng — với ``override=False`` python-dotenv **không** nạp giá trị từ file).
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import dotenv_values


def project_root() -> Path:
    """Thư mục chứa ``autokey/`` và ``app.py``."""
    return Path(__file__).resolve().parent.parent


def env_file_path() -> Path:
    return project_root() / ".env"


def _sanitize_env_value(value: str) -> str:
    """Trim whitespace và bóc 1 lớp quote nếu có."""
    v = value.strip()
    if len(v) >= 2 and v[0] in "'\"" and v[-1] == v[0]:
        v = v[1:-1].strip()
    return v


def load_project_env(*, override: bool = True) -> bool:
    """
    Đọc ``<project_root>/.env`` vào ``os.environ``.

    Args:
        override: ``True`` (mặc định) để giá trị trong ``.env`` thắng biến hệ thống.

    Returns:
        ``True`` nếu file ``.env`` tồn tại và đã gọi ``load_dotenv``.
    """
    path = env_file_path()
    if not path.is_file():
        return False

    # utf-8-sig: bỏ BOM nếu Notepad lưu UTF-8 có BOM.
    values = dotenv_values(path, encoding="utf-8-sig")
    for key, raw_value in values.items():
        if key is None:
            continue
        if raw_value is None:
            continue
        value = _sanitize_env_value(str(raw_value))
        existing = _sanitize_env_value(os.getenv(key, ""))

        # Không ghi đè giá trị đang có bằng chuỗi rỗng từ .env.
        if value == "":
            continue

        if override or not existing:
            os.environ[key] = value

    return True


def get_openai_api_key() -> str:
    """
    Lấy OPENAI_API_KEY sau khi load .env project.

    - Ưu tiên giá trị không rỗng.
    - Không trả về key nếu rỗng.
    """
    load_project_env()
    for name in ("OPENAI_API_KEY", "OPENAI_APIKEY", "OPENAI_KEY"):
        value = _sanitize_env_value(os.getenv(name, ""))
        if value:
            return value
    return ""


def get_youtube_api_key() -> str:
    """Lấy YouTube Data API key sau khi load .env project."""
    load_project_env()
    for name in ("YOUTUBE_API_KEY", "YOUTUBE_KEY"):
        value = _sanitize_env_value(os.getenv(name, ""))
        if value:
            return value
    return ""
