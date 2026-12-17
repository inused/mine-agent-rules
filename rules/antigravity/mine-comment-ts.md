---
trigger: glob
globs: "**/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/*.cjs"
description: TypeScript 与 JavaScript JSDoc 注释规范与完整示例
---

# JavaScript / TypeScript 注释格式与完整示例

## 格式规则

- 使用 JSDoc。
- **JavaScript**：没有类型时写 `@param {类型} 名称 含义`、`@returns {类型} 含义`；对象字段按已有类型，或用 `@typedef` + `@property` 逐项说明。
- **TypeScript**：优先引用已有的准确类型（接口、枚举、联合类型），不在 JSDoc 里重复 `{类型}`；接口的每个字段在字段上方写文档注释。
- **同步抛错和 Promise 拒绝要分开写**：普通函数写“同步抛出”；`async` 函数写“返回的 Promise 被拒绝”。
- **回调**：写清什么时候被调用、参数含义、调用方需要做什么清理（取消订阅、关闭资源）。
- 接口字段或类属性较多（如超过 5 个）时按用途空行分组，不调整原有字段顺序。
- 多取值说明与全规范保持一致：1~2 个简短条件用一句话写清，3 个及以上取值或单条较长时统一换行用 `- ` 列出；对象子属性在 TypeScript 里直接写在 `interface` 字段上，纯 JS 可用 `@param options.prop`。

## 完整示例（`example.ts`）

```typescript
/**
 * 用户资料格式化示例：演示 TypeScript / JavaScript 注释的写法
 *
 * 【规范说明】业务含义均为虚构，只演示写法；带【规范说明】的行是讲解，写真实代码时不要出现
 */

/** 用户姓名最多保留的字符数，单位：字符。超出的部分在 createUser 中被截断，不会报错 */
export const MAX_NAME_LENGTH = 32;

/** 用户性别，数值与上游用户系统的 sex 字段一致 */
export enum Sex {
  /** 未知：用户资料里没有性别信息 */
  Unknown = 0,
  /** 男 */
  Male = 1,
  /** 女 */
  Female = 2,
  /** 保密：用户主动选择不公开，展示时不显示性别 */
  Private = 3,
}

/** 一个用户的基本资料 */
export interface User {
  // --- 基本信息 ---
  /** 用户姓名，已按 MAX_NAME_LENGTH 截断 */
  name: string;
  /** 用户年龄，单位：岁 */
  age: number;
  /** 用户性别；undefined 表示从未设置过 */
  sex?: Sex;

  // --- 账户状态 ---
  /** 账户是否启用；false 表示已停用，禁止登录 */
  active: boolean;
  /** 账户注册时间，Unix 毫秒时间戳 */
  createdAt: number;
  /** 最近一次登录时间，Unix 毫秒时间戳；undefined 表示从未登录过 */
  lastLoginAt?: number;
}

/**
 * 创建用户资料
 *
 * @param name 用户姓名，超过 MAX_NAME_LENGTH 个字符的部分会被截断
 * @param age 用户年龄，单位：岁
 * @param sex 用户性别；不传表示从未设置过
 * @returns 新建的用户资料对象，默认启用并以当前时间作为注册时间
 */
export function createUser(name: string, age: number, sex?: Sex): User {
  return {
    name: name.slice(0, MAX_NAME_LENGTH),
    age,
    sex,
    active: true,
    createdAt: Date.now(),
  };
}

/**
 * 把用户资料格式化成一行展示文本
 *
 * @param user 用户资料
 * @param address 居住地址
 *   - 非空字符串：原样展示
 *   - 空字符串：不抛出，原样展示
 *   - undefined：同步抛出 Error
 * @param withSex 是否在末尾追加性别；true 时追加（性别未设置、未知或保密时仍不追加），false 时不追加
 * @returns 形如 `张三, 年龄: 20, 地址: 北京` 的一行文本；追加性别时末尾多出 `, 性别: 男`
 * @throws {Error} address 为 undefined 时同步抛出（不是 Promise 拒绝）
 */
export function formatLine(user: User, address: string | undefined, withSex = false): string {
  if (address === undefined) {
    throw new Error("address 参数必需");
  }
  const line = `${user.name}, 年龄: ${user.age}, 地址: ${address}`;
  if (!withSex) return line; // 调用方没要求展示性别，直接返回基础文本
  if (user.sex === Sex.Male) return `${line}, 性别: 男`;
  if (user.sex === Sex.Female) return `${line}, 性别: 女`;
  return line; // 未设置、未知、保密都不展示，避免出现“性别: undefined”
}

/**
 * 异步读取用户资料，失败时最多重试 2 次
 *
 * @param id 用户 ID，必须是正整数
 * @param fetchUser 实际发起请求的函数；返回 undefined 表示用户不存在，Promise 被拒绝表示请求失败
 * @param onRetry 每次重试前调用，参数是即将进行的重试序号（第 1 次重试传 1）。首次请求不触发；回调里抛出的错误会中断重试，并让返回的 Promise 被拒绝
 * @returns 用户资料；用户不存在时为 undefined
 * @throws 本函数是 async 函数：id 不合法、请求最终失败时，返回的 Promise 被拒绝，不会同步抛出
 */
export async function loadUser(
  id: number,
  fetchUser: (id: number) => Promise<User | undefined>,
  onRetry?: (attempt: number) => void,
): Promise<User | undefined> {
  if (!Number.isInteger(id) || id <= 0) throw new Error("id 必须是正整数");
  for (let attempt = 0; ; attempt++) {
    try {
      return await fetchUser(id);
    } catch (err) {
      if (attempt >= 2) throw err; // 已重试 2 次仍失败，把最后一次的错误交给调用方
      onRetry?.(attempt + 1);
    }
  }
}
```
