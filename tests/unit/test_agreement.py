"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

from src.app.common.config import ConfigManager
from src.app.common.database import Database


def test_agreement_version_default_is_zero(tmp_db):
    """默认视为未同意协议：版本号为 0。"""
    assert ConfigManager.get_setting("agreementVersion") == 0


def test_agreement_version_persisted(tmp_db):
    """同意协议后版本号持久化到数据库，清空内存缓存后仍可读到。"""
    ConfigManager.set_setting("agreementVersion", 1)
    Database()._settings_cache.clear()
    assert ConfigManager.get_setting("agreementVersion") == 1
