**[English](README_EN.md)** | **简体中文**

# 📸 document-runtime-screenshots 文档运行时截图 Skill

<p align="center">
  <img alt="平台支持" src="https://img.shields.io/badge/平台-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Android%20%7C%20iOS-green">
  <img alt="Web自动化" src="https://img.shields.io/badge/Web-Playwright-blue">
  <img alt="隐私优先" src="https://img.shields.io/badge/隐私-优先保护-orange">
  <img alt="开源协议" src="https://img.shields.io/badge/许可-Apache%202.0-orange">
</p>

> 让 AI 在编写文档时自动截取真实的应用运行截图，一键嵌入 README、教程和发布说明

document-runtime-screenshots 是一个 Claude Code / Codex Skill。将本目录放置到 AI 工具的 skill 目录后，AI 在为项目编写文档时会自动读取本 skill 的指令，完成"发现项目启动命令 → 启动应用 → 截取运行截图 → 嵌入 Markdown 文档"的完整流程。支持 Web 应用（Playwright）、Windows / macOS 桌面窗口、Android 设备和 iOS 模拟器五大平台，内置严格的隐私保护机制。

<br/>

## ✨ 核心功能

- **🌐 Web 自动化截图**：基于 Playwright 的浏览器截图，支持 chromium / firefox / webkit / Edge，可截取全页或特定元素
- **🖥️ Windows 桌面截图**：通过 Win32 `PrintWindow` API 截取指定 HWND / PID / 窗口标题的单个窗口
- **🍎 macOS 桌面截图**：通过 `screencapture -l` 按 Window ID 精确截取单个窗口
- **📱 Android 设备截图**：通过 `adb` 按设备序列号截取指定设备或模拟器屏幕
- **📲 iOS 模拟器截图**：通过 `xcrun simctl` 按 UDID 截取指定模拟器屏幕
- **🛡️ 隐私优先设计**：所有桌面 / 移动脚本强制要求明确的目标标识和用户确认，拒绝全屏截图
- **✏️ 敏感内容遮盖**：Web 截图支持 CSS 选择器级别的敏感元素遮盖（token、邮箱、API 密钥等）
- **📝 Markdown 自动嵌入**：通过标记块 `<!-- runtime-screenshots:start/end -->` 实现截图的自动插入和更新
- **📦 批量截图清单**：JSON manifest 驱动的批量截图，一次配置即可截取多个页面 / 状态
- **📋 结果清单生成**：自动生成 `screenshots-manifest.json` 元数据，便于后续处理和集成
- **📐 视口精确控制**：支持自定义 viewport 尺寸，适配桌面端和移动端的响应式截图需求
- **🔍 截图完整性验证**：自动检查文件大小（≥ 1024 bytes），防止生成空白或损坏的截图

<br/>

## 🚀 安装

本项目是一个 **Skill**，不是独立运行的应用程序。需要将整个目录放置到 AI 工具的 skill 目录中，AI 会在需要截图时自动调用。

### Claude Code 安装
```bash
# 将本 skill 复制到 Claude Code 的 skill 目录
cp -r document-runtime-screenshots ~/.claude/skills/document-runtime-screenshots
```

### OpenAI Codex 安装
```bash
# 将本 skill 复制到 Codex 的 skill 目录
cp -r document-runtime-screenshots ~/.codex/skills/document-runtime-screenshots
```

### 前置条件
AI 在执行截图时，会根据目标项目的类型检查以下依赖：

| 依赖 | 用途 | 何时需要 |
|------|------|----------|
| **Node.js**（支持 ESM） | 运行 Web 截图脚本 | Web 项目截图时 |
| **Playwright** | 浏览器自动化引擎 | Web 项目截图时，需在目标项目中安装 |
| **Python 3.6+** | 运行截图插入和移动端脚本 | 所有项目 |
| **adb** | Android 设备通信 | Android 项目截图时 |
| **xcrun**（Xcode CLI Tools） | iOS 模拟器通信 | iOS 项目截图时 |

> **注意**：以上依赖由 AI 在运行时按需检查和提示安装，无需预先全部准备。

<br/>

## 🛠️ 工作原理

安装本 skill 后，当你要求 AI 为项目文档添加截图时，AI 会自动执行以下流程：

```
用户请求："给 README 加上应用运行截图"
    ↓
AI 读取 SKILL.md → 理解截图工作流
    ↓
1. 分类项目类型（Web / 桌面 / 移动）
    ↓
2. 发现项目的启动命令（npm run dev / manage.py 等）
    ↓
3. 启动或复用本地应用 → 等待健康信号
    ↓
4. 规划截图集（哪些页面 / 状态最有价值）
    ↓
5. 调用对应平台的截图脚本
    ↓
6. 将截图保存到 docs/assets/screenshots/
    ↓
7. 自动插入 Markdown 文档（标记块管理）
    ↓
8. 验证：文件存在、路径正确、无隐私泄露
```

<br/>

## 📄 截图配置（Web 截图 Manifest）

Web 截图通过 JSON manifest 驱动，定义目标 URL、默认参数和截图清单。AI 会根据项目情况自动生成此配置。

```json
{
  "baseUrl": "http://localhost:3000",
  "outDir": "docs/assets/screenshots",
  "browser": "chromium",
  "headless": true,
  "resultFile": "screenshots-manifest.json",
  "defaults": {
    "viewport": { "width": 1280, "height": 720 },
    "fullPage": false,
    "waitUntil": "networkidle",
    "timeoutMs": 30000,
    "deviceScaleFactor": 1,
    "redactSelectors": ["[data-sensitive]", ".token"]
  },
  "shots": [
    {
      "name": "dashboard-overview",
      "path": "/",
      "alt": "Dashboard overview with project health metrics",
      "waitFor": "main",
      "redactSelectors": [".email", "[data-private]"]
    },
    {
      "name": "settings-page",
      "path": "/settings",
      "alt": "Application settings page",
      "clipSelector": ".settings-panel",
      "viewport": { "width": 390, "height": 844 }
    }
  ]
}
```

### 顶层字段
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `baseUrl` | 字符串 | 是 | 应用的基础 URL |
| `outDir` | 字符串 | 否 | 输出目录，默认 `docs/assets/screenshots` |
| `browser` | 字符串 | 否 | 浏览器引擎：`chromium` / `firefox` / `webkit`，默认 `chromium` |
| `channel` | 字符串 | 否 | 浏览器通道，如 `msedge` |
| `headless` | 布尔 | 否 | 是否无头模式，默认 `true` |
| `resultFile` | 字符串 | 否 | 结果清单文件名，默认 `screenshots-manifest.json` |
| `defaults` | 对象 | 否 | 所有 shot 的默认参数 |
| `shots` | 数组 | 是 | 截图清单 |

### shots 元素字段
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | 字符串 | 是 | 截图名称（用于文件名 slug） |
| `path` | 字符串 | 是 | 相对路径或完整 URL |
| `alt` | 字符串 | 否 | Markdown alt 文本 |
| `caption` | 字符串 | 否 | 图片说明文字 |
| `waitFor` | 字符串 | 否 | 等待的 CSS 选择器 |
| `waitForState` | 字符串 | 否 | 等待状态，默认 `visible` |
| `waitMs` | 数字 | 否 | 额外固定等待时间（毫秒） |
| `clipSelector` | 字符串 | 否 | 截取特定元素的选择器 |
| `fullPage` | 布尔 | 否 | 是否截取全页，默认 `false` |
| `viewport` | 对象 | 否 | 自定义视口尺寸 |
| `redactSelectors` | 数组 | 否 | 追加的敏感内容遮盖选择器 |
| `fileName` | 字符串 | 否 | 自定义输出文件名 |

<br/>



## 🔧 技术特性

### Web 截图引擎
- **Playwright 驱动**：支持 chromium、firefox、webkit 三大引擎，可切换为 Edge 等特定通道
- **智能等待策略**：`waitUntil: "networkidle"` + CSS 选择器等待 + 可选固定延时，三重保障页面就绪
- **元素级截图**：`clipSelector` 支持截取页面中特定元素，而非整个视口
- **隐私遮盖层**：通过 DOM 注入遮盖层（z-index: 2147483647），对敏感选择器匹配的元素覆盖灰色矩形
- **Playwright 动态解析**：支持 pnpm 的 `.pnpm` 目录结构，自动搜索项目中的 Playwright 安装

### 桌面截图引擎
| 平台 | 技术方案 | 精确范围 |
|------|----------|----------|
| **Windows** | Win32 `PrintWindow` API（flag=2） | 特定 HWND 窗口 |
| **macOS** | `screencapture -l <window_id>` | 特定 Window ID |

### 移动截图引擎
| 平台 | 技术方案 | 精确范围 |
|------|----------|----------|
| **Android** | `adb -s SERIAL exec-out screencap -p` | 特定设备序列号 |
| **iOS** | `xcrun simctl io UDID screenshot` | 特定模拟器 UDID |

### Markdown 插入引擎
- **标记块管理**：`<!-- runtime-screenshots:start/end -->` 标记块实现幂等更新，重复运行不会产生重复内容
- **智能路径计算**：自动计算从 Markdown 文件到图片的相对路径，支持嵌套目录结构
- **灵活插入位置**：支持 `after-h1`（H1 标题后）和 `end`（文件末尾）两种位置

### 通用特性
- **安全拒绝机制**：所有桌面 / 移动脚本强制要求 `--confirmed-target` / `-ConfirmedTarget` 标志
- **文件完整性验证**：所有脚本检查截图文件大小 ≥ 1024 bytes，防止空白截图
- **跨平台兼容**：Node.js（Web）、PowerShell（Windows）、Bash（macOS）、Python（Android / iOS / Markdown）
- **零侵入**：作为独立 skill 目录存在，不修改目标项目的任何文件

<br/>

## 📌 使用须知

### Web 截图
- **Playwright 安装**：目标项目需安装 Playwright（`npm install playwright`），或通过 `NODE_PATH` 环境变量指定
- **浏览器安装**：首次使用需运行 `npx playwright install chromium`（或对应引擎）
- **viewport 推荐**：桌面端 `1280x720`，移动端 `390x844`

### 桌面截图
- **用户确认**：所有桌面截图脚本强制要求明确的目标标识和 `--confirmed-target` 标志，不会自动回退到全屏截图
- **Windows**：部分系统窗口可能需要管理员权限
- **macOS**：可能需要在"系统设置 > 隐私与安全性 > 屏幕录制"中授权

### 移动截图
- **Android**：需要 `adb` 已安装且设备 / 模拟器已连接
- **iOS**：需要 Xcode Command Line Tools 和运行中的模拟器
- **仅限测试设备**：始终使用测试设备或模拟器，不要连接生产设备

### 通用
- **测试数据优先**：优先使用测试数据或 demo 数据，避免截取包含真实用户信息的画面
- **敏感内容检查**：截图前检查是否包含 API 密钥、token、邮箱、手机号等敏感信息
- **文件存储位置**：默认存储在 `docs/assets/screenshots/`，优先使用项目已有的文档资源目录

<br/>

## ⚠️ 免责声明

**使用本 Skill 前请务必阅读并同意以下条款：**

1. **合法用途**：仅限在您拥有合法访问权限的系统和设备上使用
2. **隐私保护**：截图可能包含敏感信息，请在分享前仔细检查截图内容
3. **测试数据优先**：建议使用测试账户、fixture 数据或 demo 数据进行截图，避免截取真实用户数据
4. **数据安全**：本 Skill 不收集、不传输任何用户数据，截图仅保存在本地
5. **风险自担**：因使用本 Skill 导致的任何问题由用户自行承担
6. **桌面截图注意**：桌面截图可能捕获到屏幕上的其他窗口内容，请确保目标窗口外无敏感信息

<br/>

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request 来改进这个项目！

---

**让每一份文档都有真实的运行截图** - 自动化你的文档截图工作流 📸
