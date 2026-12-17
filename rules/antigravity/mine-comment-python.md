---
trigger: glob
globs: "**/*.py, **/*.pyi"
description: Python 文档注释与全量行内注释示例规范
---

# Python 注释格式与完整示例

## 格式规则

- 模块、类、函数使用 docstring，函数用 Google 风格，顺序为 `Args` → `Raises` → `Returns`（生成器用 `Yields`，不写 `Returns`）。
- 参数写成 `名称 (类型): 含义`，即使签名已有类型注解也保留类型，保证 docstring 单独看也完整；无类型注解时同样写类型，不引入不兼容语法。
- 属性、全局常量在赋值语句下方用字符串写文档。类属性在类里注释一次，`__init__` 里不再重复；实例属性在 `__init__` 的赋值语句下方注释。
- 1~2 个简短条件一句话写清；3 个及以上取值或单条较长时，换行用 `- ` 列出。
- dict 参数及返回的 dict，用 `- key (类型): 含义` 逐项列出所有支持的 key、具体格式样例和可选值含义。
- `Raises` 触发条件与代码判断一致（例如代码判 `is None`，就写“为 None 时”，不写“为空时”）。
- 不为补注释擅自开启 `from __future__ import annotations`。

## 完整文档注释示例（`example.py`）

```python
"""用户资料格式化示例模块：演示 Python 注释的写法

【规范说明】本文件是写法示范，业务含义均为虚构。带【规范说明】的行是讲解，写真实代码时不要出现。
模块注释说明这个文件负责什么，不写成文件名的翻译
"""

from typing import Iterator

MAX_NAME_LENGTH: int = 32
"""用户姓名最多保留的字符数，单位：字符。超出的部分在创建 UserProfile 时被截断，不会报错"""

SEX_TEXT: dict[int, str] = {0: "未知", 1: "男", 2: "女"}
"""性别数值到展示文字的映射。key 是性别数值，value 是展示文字；不含 3（保密）和 None（未设置），这两种情况不展示性别"""


class UserProfile:
    """一个用户的基本资料，并负责把资料格式化成一行展示文本

    实例创建后字段不会被本类修改，可以在多个地方重复调用 format_line
    """

    default_city: str = "未填写"
    """用户没填居住城市时展示的文字。类属性，所有实例共用"""

    def __init__(
        self,
        name: str,
        age: int,
        city: str | None = None,
        other: dict | None = None,
    ):
        """创建用户资料

        Args:
            name (str): 用户姓名，超过 MAX_NAME_LENGTH 个字符的部分会被截断
            age (int): 用户年龄，单位：岁
            city (str | None): 居住城市，为 None 或空字符串时回落到 default_city
            other (dict | None): 其他个性化信息，为 None 时按“没有任何额外信息”处理。支持的 key 如下，不在下面的 key 会被忽略：
                - birth (str): 生日，格式 `2026-10-21 15:30:59`（年-月-日 时:分:秒，24 小时制）
                - sex (int | None): 性别。0:未知，1:男，2:女，3:保密，None:从未设置过
                - tags (list[str]): 用户标签，每个元素是一个标签文本
        """
        # --- 基本信息 ---
        self.name = name[:MAX_NAME_LENGTH]
        """用户姓名，已按 MAX_NAME_LENGTH 截断"""
        self._age = age
        """用户年龄，单位：岁"""
        self.city = city or self.default_city
        """居住城市，未填写时为 default_city"""

        # --- 扩展信息 ---
        self._other = other or {}
        """其他个性化信息，key 含义同构造参数 other；没有传入时是空字典"""
        self._birth: str | None = self._other.get("birth")
        """用户生日字符串，格式同 other["birth"]；未填写时为 None"""
        self._tags: list[str] = list(self._other.get("tags", []))
        """用户标签列表的副本，避免外部修改原字典影响当前实例"""

    def format_line(self, address: str | None, email: str, with_sex: bool = False) -> str:
        """把用户资料格式化成一行展示文本

        Args:
            address (str | None): 居住地址
                - 非空字符串: 原样展示
                - 空字符串: 不抛出，原样展示
                - None: 抛出 ValueError
            email (str): 电子邮箱，原样展示，不做格式检查
            with_sex (bool): 是否在末尾追加性别；True 时追加（用户性别为 None、未知或保密时仍不追加），False 时不追加

        Raises:
            ValueError: address 为 None 时抛出

        Returns:
            str: 形如 `张三, 年龄: 20, 电子邮箱: a@b.com, 地址: 北京` 的一行文本；
                追加性别时末尾多出 `, 性别: 男`
        """
        if address is None:
            raise ValueError("address 参数必需")
        line = f"{self.name}, 年龄: {self._age}, 电子邮箱: {email}, 地址: {address}"
        if not with_sex:
            return line  # 调用方没要求展示性别，直接返回基础文本
        sex = self._other.get("sex")
        if sex not in SEX_TEXT:
            # sex 是 None（从未设置）或 3（保密）：都不展示，避免出现“性别: None”
            return line
        return f"{line}, 性别: {SEX_TEXT[sex]}"


def iter_tags(profile: UserProfile, limit: int = 3) -> Iterator[str]:
    """按顺序逐个产出用户的标签

    Args:
        profile (UserProfile): 用户资料对象，标签取自它的 other["tags"]；没有这个 key 时一个也不产出
        limit (int): 最多产出几个标签。0 表示一个也不产出；负数按 0 处理

    Yields:
        str: 一个标签文本，顺序与 other["tags"] 中一致
    """
    for tag in profile._other.get("tags", [])[: max(limit, 0)]:
        yield tag


def build_message_filter(at_me: bool | None = None, ignore_own: bool = True) -> dict:
    """生成消息筛选配置，决定哪些消息会触发 handler

    Args:
        at_me (bool | None): 是否只处理 @ 当前账号的消息
            - True: 只处理 @ 当前账号的消息
            - False: 全部处理
            - None: 使用服务端给该账号配置的默认值
        ignore_own (bool): 是否忽略当前账号自己发送的消息；True 时不触发 handler，False 时照常触发 handler

    Returns:
        dict: 筛选配置，key 如下：
            - at_me (bool | None): 同参数 at_me，原样带入
            - ignore_own (bool): 同参数 ignore_own，原样带入
    """
    return {"at_me": at_me, "ignore_own": ignore_own}
```

## 全量行内注释好坏对照示例（`inline_cases.py`）

```python
"""行内注释的好坏对照示例

【规范说明】每个场景先给【坏】再给【好】。业务含义均为虚构，只演示写法；
带【规范说明】的行是讲解，写真实代码时不要出现。其他语言只需换注释符号
"""

import re
from decimal import ROUND_HALF_UP, Decimal
from enum import IntEnum

STATUS_PAID = 2
RETRY_LIMIT = 3
REFUND_DAYS = 7


def branch_case(status, order):
    # 【坏】复述条件，没有信息
    if status == 2:  # 如果状态等于 2
        pass
    # 【好】说明走到这里意味着什么、为什么这样处理
    if status == STATUS_PAID:
        # 已支付订单：只补发发货通知，不会再次扣款
        pass


def early_return_case(items):
    if not items:
        # 空购物车不算错误（用户可能刚清空），直接返回 0 元，不走后面的优惠计算
        return 0
    return len(items)


def boundary_case(page_size):
    # 【坏】# 防止出错
    # 【好】
    page_size = min(page_size, 100)  # 接口一页最多返回 100 条，超过会被服务端拒绝，所以截到 100
    return page_size


def counterintuitive_case(raw):
    # 注意：Python 的 round() 是“四舍六入五成双”，round(2.5) 得 2，不是 3。
    # 金额要按“四舍五入”算，所以用 Decimal 的 ROUND_HALF_UP，不能用 round()
    return Decimal(raw).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# 匹配形如 "2026-10-21 15:30:59" 的时间，各段含义：
#   (\d{4})-(\d{2})-(\d{2})   年-月-日
#   \s                        中间一个空白字符
#   (\d{2}):(\d{2}):(\d{2})   时:分:秒
TIME_PATTERN = re.compile(r"(\d{4})-(\d{2})-(\d{2})\s(\d{2}):(\d{2}):(\d{2})")


def bitmask_case(permission):
    # permission 是位掩码：第 0 位=可读，第 1 位=可写，第 2 位=可删除。
    # 例：permission=0b101 表示可读、可删除，不可写
    return bool(permission & 0b010)  # 只看第 1 位：是否可写


def condition_case(order, now):
    # 满足以下全部条件才允许退款：
    #   1) 订单已支付  2) 距支付不超过 REFUND_DAYS 天  3) 没有发起过退款
    return (
        order.paid
        and (now - order.paid_at).days <= REFUND_DAYS
        and not order.has_refund
    )


class Sex(IntEnum):
    """用户性别，数值与上游用户系统的 sex 字段一致"""

    UNKNOWN = 0
    """未知：用户资料里没有性别信息"""
    MALE = 1
    """男"""
    FEMALE = 2
    """女"""
    PRIVATE = 3
    """保密：用户主动选择不公开，展示时不显示性别"""


RETRY_BACKOFF_SECONDS = 2
"""第 n 次重试前等待 2*n 秒。RETRY_LIMIT=3 时，一次调用最多发出 4 次请求（1 次正常 + 3 次重试）"""


def swallow_error_case(cache, key, logger):
    try:
        cache.delete(key)
    except ConnectionError:
        # 缓存服务连不上时不影响主流程：缓存条目最多 60 秒后自己过期，
        # 所以只记警告日志，不向上抛出
        logger.warning("清理缓存失败，等待自然过期 key=%s", key)


def lock_case(order_lock, stock):
    with order_lock:
        # 加锁范围必须同时覆盖“查库存”和“扣库存”两步。只锁扣库存的话，
        # 两个请求可能都查到库存为 1，然后各扣一次，库存变成 -1
        if stock.count > 0:
            stock.count -= 1


def compat_case(user_id):
    # 兼容 v1 客户端：v1 传来的用户 ID 是字符串，这里转成整数后再处理。
    # v1 客户端全部下线后可以删掉这个分支
    if isinstance(user_id, str):
        user_id = int(user_id)
    return user_id


def performance_case(ids, all_ids):
    # ids 可能有上万个，在循环里反复用列表做 in 判断会很慢，所以先转成集合再查
    wanted = set(ids)
    return [i for i in all_ids if i in wanted]


def loop_case(rows, limit):
    total = 0
    for row in rows:
        if row.deleted:
            continue  # 已软删除的行不参与统计
        total += row.amount
        if total >= limit:
            break  # 额度已用完，后面的行不再处理，留给下一批
    return total


def default_case(config):
    # 没配置或配成 0 时都用默认的 30 秒（0 在这里不代表“不超时”）
    return config.get("timeout") or 30


def unit_case(ts_ms):
    return ts_ms / 1000  # 上游给的时间戳单位是毫秒，转成秒再用


def contract_case(resp):
    # 支付网关返回的 code：0 成功；1001 余额不足；其他值一律按失败处理
    return resp["code"] == 0


def status_flow_doc():
    # 订单状态只能按 待支付 → 已支付 → 已发货 → 已完成 单向前进；
    # 取消只能发生在 待支付 和 已支付，已发货之后不允许取消
    pass


def shortcut_case(path):
    # 【坏】先简单处理
    # 【好】shortcut: 一次读入整个文件，文件超过 100 MB 时内存会不够，到那时改成按块读取
    with open(path, encoding="utf-8") as f:
        return f.read()


def bad_comments_case(users):
    i = 0
    i += 1  # 【坏】i 加 1
    # 【坏】循环用户列表
    for user in users:
        pass
    # 【坏】返回结果
    return i
```
