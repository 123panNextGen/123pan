"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

import logging

from src.app.common.log import get_logger, set_log_level


def test_set_log_level_only_affects_managed_loggers():
    """调整日志等级不应误改第三方 logger，避免产生大量无关日志。"""
    third_party = logging.getLogger("test_third_party_lib")
    third_party.setLevel(logging.WARNING)

    app_logger = get_logger("test_app_module")
    set_log_level("DEBUG")

    assert app_logger.level == logging.DEBUG
    assert third_party.level == logging.WARNING


def test_get_logger_does_not_propagate():
    """应用 logger 自带 handler，不应再向 root 传播导致重复输出。"""
    logger = get_logger("test_propagate_module")
    assert logger.propagate is False
    assert logger.handlers
