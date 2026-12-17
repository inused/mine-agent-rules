---
trigger: glob
globs: "**/*.java"
description: Java JavaDoc 注释规范与完整示例
---

# Java 注释格式与完整示例

## 格式规则

- 类、接口、枚举、构造器、方法、字段使用 JavaDoc。方法用 `@param`、`@return`、`@throws` 说明实际契约。
- 类型从签名里就能看到，`@param` 和 `@return` 不重复类型，只写含义。`void` 方法不写 `@return`，不伪造返回值。
- `@throws` 写触发条件，并与代码里的判断一致（“为 null 时”还是“为空串时”要分清）。
- 包说明沿用项目方式（已有 `package-info.java` 就沿用），不为补注释新增无用文件。
- 枚举每个值单独写 JavaDoc；字段写含义、单位、`null` 的意思。
- 字段较多（如超过 5 个）时按用途空行分组，不调整原有字段顺序。
- 多取值说明与全规范保持一致：1~2 个简短条件用一句话写清，3 个及以上取值或单条较长时统一换行用 `- ` 列出（不强行写 HTML 列表标签）。

## 完整示例（`Example.java`）

```java
package demo;

import java.util.ArrayList;
import java.util.List;

/**
 * 用户资料格式化示例：演示 Java 注释的写法
 *
 * 【规范说明】业务含义均为虚构，只演示写法；带【规范说明】的行是讲解，写真实代码时不要出现
 * 实例创建后字段不会被修改，可以并发调用 {@link #formatLine}
 */
public class Example {

    /** 用户姓名最多保留的字符数，单位：字符。超出的部分在构造时被截断，不会报错 */
    public static final int MAX_NAME_LENGTH = 32;

    /** 性别。数值与上游用户系统的 sex 字段一致 */
    public enum Sex {
        /** 未知：用户资料里没有性别信息 */
        UNKNOWN,
        /** 男 */
        MALE,
        /** 女 */
        FEMALE,
        /** 保密：用户主动选择不公开，展示时不显示性别 */
        PRIVATE
    }

    // --- 基础资料 ---

    /** 用户姓名，已按 {@link #MAX_NAME_LENGTH} 截断 */
    private final String name;

    /** 用户昵称；null 表示未设置，展示时回退为姓名 */
    private final String nickname;

    /** 用户年龄，单位：岁 */
    private final int age;

    /** 用户性别；null 表示从未设置过 */
    private final Sex sex;

    // --- 账户状态 ---

    /** 账号是否启用；false 表示已停用 */
    private final boolean active;

    /** 注册时间戳，单位：毫秒（UTC 纪元毫秒） */
    private final long createdAtMs;

    /**
     * 创建用户资料
     *
     * @param name 用户姓名，超过 {@link #MAX_NAME_LENGTH} 个字符的部分会被截断
     * @param nickname 用户昵称；传 null 表示未设置
     * @param age 用户年龄，单位：岁
     * @param sex 用户性别；传 null 表示从未设置过
     * @param active 账号是否启用
     * @param createdAtMs 注册时间戳，单位：毫秒
     */
    public Example(
            String name,
            String nickname,
            int age,
            Sex sex,
            boolean active,
            long createdAtMs) {
        this.name = name.length() > MAX_NAME_LENGTH ? name.substring(0, MAX_NAME_LENGTH) : name;
        this.nickname = nickname;
        this.age = age;
        this.sex = sex;
        this.active = active;
        this.createdAtMs = createdAtMs;
    }

    /**
     * 把用户资料格式化成一行展示文本
     *
     * @param address 居住地址
     *                - 非空字符串：原样展示
     *                - 空字符串：不抛出，原样展示
     *                - null：抛出 IllegalArgumentException
     * @param email 电子邮箱，原样展示，不做格式检查
     * @param withSex 是否在末尾追加性别；true 时追加（性别为 null、保密或未知时仍不追加），false 时不追加
     * @return 形如 {@code 张三, 年龄: 20, 电子邮箱: a@b.com, 地址: 北京} 的一行文本；追加性别时末尾多出 {@code , 性别: 男}
     * @throws IllegalArgumentException address 为 null 时抛出
     */
    public String formatLine(String address, String email, boolean withSex) {
        if (address == null) {
            throw new IllegalArgumentException("address 参数必需");
        }
        String displayName = nickname != null ? nickname : name;
        String line = displayName + ", 年龄: " + age + ", 电子邮箱: " + email + ", 地址: " + address;
        if (!withSex || sex == null) {
            return line; // 不要求展示性别，或从未设置过性别：返回基础文本
        }
        switch (sex) {
            case MALE:
                return line + ", 性别: 男";
            case FEMALE:
                return line + ", 性别: 女";
            default:
                // 未知和保密都不展示，避免出现“性别: 未知”误导读者
                return line;
        }
    }

    /**
     * 返回用户的前几个标签
     *
     * @param tags 全部标签，按用户添加顺序排列
     * @param limit 最多返回几个。0 返回空列表；负数按 0 处理
     * @return 新建的列表，修改它不影响 tags；tags 没有元素或 limit 为 0 时返回空列表
     */
    public static List<String> firstTags(List<String> tags, int limit) {
        return new ArrayList<>(tags.subList(0, Math.min(Math.max(limit, 0), tags.size())));
    }
}
```
