"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

# 123 云盘公告：免费用户下载流量调整
# 来源：https://www.123pan.com/Notice/?id=810149
# 内容为公告快照（2026-12-01），如官方更新请同步修改。
TRAFFIC_LIMIT_NOTICE_URL = "https://www.123pan.com/Notice/?id=810149"
TRAFFIC_LIMIT_NOTICE_TITLE = "123云盘商品中心升级及会员停售公告"
TRAFFIC_LIMIT_NOTICE_CONTENT = """尊敬的123云盘用户：

123云盘商品中心迎来全新升级。新的权益套餐正在分批开放，开放期间，各账号的可购商品以商品中心展示为准。

现有会员商品最迟2027年1月1日0点0分停止新购。停售前已购买的会员权益可继续按购买时约定权益使用至原到期日。已签约连续包月或连续包年的用户，如未主动取消订阅且后续续费成功，仍可按原订阅时约定享受对应会员权益。

123云盘商品中心升级后，提供了多种权益套餐。您可按需购买单个套餐，也可组合购买。
● 新套餐全量开放后，已有会员用户亦可购买，会员权益在有效期内可与新套餐同时生效。
● 重复购买同一套餐：新购时长接续到当前服务期之后，当期容量和流量额度保持不变。
● 购买不同套餐：各套餐独立生效、分别到期。同时有效期间，容量和同用途流量可叠加，上限类权益取最大有效套餐权益。

本次升级中，「直链流量」已更名为「直链下载流量」，「分享流量」已更名为「分享下载流量」，购买和使用规则保持不变。

因存储及带宽成本大幅上升，且部分用户控制多个免费账户规避平台风控策略，消耗大量系统资源，为保障付费用户正当权益，自即日起免费用户仅支持上传平台已有文件或转存他人分享文件、不再默认获得每月免费下载流量，如有使用需求可购买套餐或使用APP完成任务获得相应权益。

如您在购买过程中有任何疑问，可通过官方在线客服或发送邮件至 service@123pan.com 与我们联系。
感谢您对123云盘的理解与支持。

123云盘
2026年12月1日"""

# 流量限制相关错误码（API 返回）
TRAFFIC_LIMIT_CODES = ("5113", "5114")

# 错误文本关键词（服务端可能只返回 message）
_TRAFFIC_KEYWORDS = (
    "下载流量",
    "上传流量",
    "流量不足",
    "流量已用完",
    "流量超出",
    "流量超限",
    "流量已用尽",
    "traffic limit",
    "traffic exceeded",
    "quota exceeded",
)


def is_traffic_related_error(error):
    """判断上传/下载失败是否与流量限制有关。"""
    text = str(error or "")
    if not text:
        return False
    if any(code in text for code in TRAFFIC_LIMIT_CODES):
        return True
    lowered = text.casefold()
    return any(keyword in lowered for keyword in _TRAFFIC_KEYWORDS)
