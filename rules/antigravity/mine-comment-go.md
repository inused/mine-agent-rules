---
trigger: glob
globs: "**/*.go"
description: Go Doc 注释与团队标签规范完整示例
---

# Go 注释格式与完整示例

## 格式规则

- 使用 Go Doc Comments，首句以被注释的符号名开头：`// NewUser 创建用户资料`
- 团队约定的 `@param`、`@return` 标签放在缩进的代码块里（`//` 后跟一个制表符）：
  - `@param 名称 类型 含义`
  - 每个返回值各写一行 `@return 类型 含义`
  - 这是团队约定，不是 Go 标准；保持一致即可。
- 普通错误通过 `error` 返回值说明：写什么条件下返回什么错误、成功时为 `nil`。`panic` 只在确实会发生、且调用方需要知道时才写。
- 包注释写在 `package` 上方，以 `Package 包名` 开头，沿用项目已有方式；不为补注释新增无用文件。
- 结构体字段、常量、枚举常量逐个写文档注释，写含义和数值来源；字段或常量较多（如超过 5 个）时按用途空行分组，不调整原有字段顺序。
- 多取值说明：1~2 个简短条件用一句话写清，3 个及以上取值或单条较长时统一换行用 `- ` 列出。

## 完整示例（`example.go`）

```go
// Package profile 演示 Go 注释的写法：负责把用户资料格式化成一行展示文本
//
// 【规范说明】业务含义均为虚构，只演示写法；带【规范说明】的行是讲解，写真实代码时不要出现
package profile

import (
	"errors"
	"fmt"
	"time"
)

// MaxNameLength 是用户姓名最多保留的字符数，单位：字符。超出的部分在 NewUser 中被截断，不会报错
const MaxNameLength = 32

// Sex 是用户性别，数值与上游用户系统的 sex 字段一致
type Sex int

const (
	// SexUnknown 未知：用户资料里没有性别信息
	SexUnknown Sex = 0
	// SexMale 男
	SexMale Sex = 1
	// SexFemale 女
	SexFemale Sex = 2
	// SexPrivate 保密：用户主动选择不公开，展示时不显示性别
	SexPrivate Sex = 3
)

// ErrNoAddress 表示调用 FormatLine 时没有提供地址
var ErrNoAddress = errors.New("address 参数必需")

// User 是一个用户的基本资料，创建后字段不会被修改，可以并发调用 FormatLine
type User struct {
	// --- 基本信息 ---
	// Name 用户姓名，已按 MaxNameLength 截断
	Name string
	// Age 用户年龄，单位：岁
	Age int
	// Sex 用户性别。nil 表示从未设置过；非 nil 时取值见 Sex 的常量
	Sex *Sex

	// --- 账户状态 ---
	// Active 账户是否启用；false 表示已停用，禁止登录
	Active bool
	// CreatedAt 账户注册时间，Unix 毫秒时间戳
	CreatedAt int64
	// LastLoginAt 最近一次登录时间，Unix 毫秒时间戳；0 表示从未登录过
	LastLoginAt int64
}

// NewUser 创建用户资料
//
//	@param name string 用户姓名，超过 MaxNameLength 个字符的部分会被截断
//	@param age int 用户年龄，单位：岁
//	@param sex *Sex 用户性别；传 nil 表示从未设置过
//	@return *User 创建好的用户资料，不会为 nil，默认启用并以当前时间作为注册时间
func NewUser(name string, age int, sex *Sex) *User {
	runes := []rune(name)
	if len(runes) > MaxNameLength {
		runes = runes[:MaxNameLength] // 按字符截断而不是按字节，避免把一个汉字截成半个
	}
	return &User{
		Name:      string(runes),
		Age:       age,
		Sex:       sex,
		Active:    true,
		CreatedAt: time.Now().UnixMilli(),
	}
}

// FormatLine 把用户资料格式化成一行展示文本
//
//	@param address *string 居住地址
//	 - 非空字符串：原样展示
//	 - 空字符串：不报错，原样展示
//	 - nil：返回 ErrNoAddress
//	@param email string 电子邮箱，原样展示，不做格式检查
//	@param withSex bool 是否在末尾追加性别；true 时追加（性别为 nil、未知或保密时仍不追加），false 时不追加
//	@return string 形如 `张三, 年龄: 20, 电子邮箱: a@b.com, 地址: 北京` 的一行文本；追加性别时末尾多出 `, 性别: 男`。出错时为空串
//	@return error address 为 nil 时返回 ErrNoAddress；成功时为 nil
func (u *User) FormatLine(address *string, email string, withSex bool) (string, error) {
	if address == nil {
		return "", ErrNoAddress
	}
	line := fmt.Sprintf("%s, 年龄: %d, 电子邮箱: %s, 地址: %s", u.Name, u.Age, email, *address)
	if !withSex || u.Sex == nil {
		return line, nil // 不要求展示性别，或从未设置过性别：返回基础文本
	}
	switch *u.Sex {
	case SexMale:
		return line + ", 性别: 男", nil
	case SexFemale:
		return line + ", 性别: 女", nil
	default:
		// 未知和保密都不展示，避免出现“性别: 未知”误导读者
		return line, nil
	}
}
```
