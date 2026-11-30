"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

from src.app.api.model import ApiCode, ApiReturnModel, FileListResponse
from src.app.common.api import Pan123
from src.app.service.file_service import FileService


class _EmptyPageSession:
    """模拟服务端 total 异常且始终返回空页的会话。"""

    def __init__(self):
        self.calls = 0

    def get_file_list(self, **_kwargs):
        self.calls += 1
        return ApiReturnModel(
            code=0,
            api_code=200,
            api_code_enum=ApiCode.success,
            msg="",
            data=FileListResponse.from_dict(
                {"code": 0, "message": "", "data": {"Total": 9999, "InfoList": []}}
            ),
        )


def test_get_dir_stops_when_server_returns_empty_page(tmp_db):
    session = _EmptyPageSession()
    service = FileService(session)

    code, items, total, all_loaded, pages = service.get_dir_by_id(
        0, all=True, limit=100
    )

    assert code == 0
    assert items == []
    assert total == 9999
    assert all_loaded is False
    # 空页应立即停止，而不是一直请求到分页上限
    assert pages == 1
    assert session.calls == 1


class _ExpiredTokenSession:
    def __init__(self):
        self.calls = 0

    def get_file_list(self, **_kwargs):
        self.calls += 1
        return ApiReturnModel(
            code=2,
            api_code=2,
            api_code_enum=ApiCode.fail,
            msg="token expired",
        )


def test_token_expired_does_not_retry_forever(tmp_db, mocker):
    service = FileService(_ExpiredTokenSession())

    pan = Pan123.__new__(Pan123)
    pan._file = service
    pan.file_page = 0
    pan.list = []
    pan.total = 0
    pan.all_file = False
    pan._list_dir_id = None
    pan.login = mocker.MagicMock(return_value=200)

    code, items = pan.get_dir_by_id(0, all=True)

    assert code == 2
    assert items == []
    assert pan.login.call_count == 1
