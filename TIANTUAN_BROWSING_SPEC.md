# 天团全网浏览执行规范 v1.0

> 生效日期: 2026-05-20 | 决策人: Beny | 架构: 双引擎(主力+隐身)

---

## 一、浏览引擎分级

```
┌─────────────────────────────────────────────────┐
│              天团浏览器梯队                       │
│                                                  │
│  主力: browser-use MCP                            │
│       CDP 连真实 Edge → 日常浏览/表单/交互         │
│                                                  │
│  后备: CloakBrowser + CloakMCP                    │
│       57个C++源码补丁 → Cloudflare/CAPTCHA绕过     │
│                                                  │
│  仅调试: chrome-devtools-mcp                      │
│      本地开发测试 → 严禁日常浏览                   │
│                                                  │
│  离线提取: jina-reader → 内容排版 → Obsidian归档   │
│                                                  │
│  视觉分析: tiantuan-vision → 截图/OCR/UI审查       │
└─────────────────────────────────────────────────┘
```

## 二、执行规则

### R1: 主力默认
- 日常网页浏览默认以 **browser-use** 作为主力工具
- 沿用现有全部浏览操作逻辑，不作改动
- CDP 模式连接真实 Edge，AI 自主操控

### R2: 隐身切换
检测到以下风控拦截时，**自动切换**调用 **CloakBrowser + CloakMCP**：
- Cloudflare 防护
- Turnstile 验证
- 人机核验 (reCAPTCHA/hCaptcha)
- 地域访问限制
- 指纹检测拦截
- 任何"请证明你是人类"的页面

### R3: 网络通路
- CloakBrowser 依托本地环境实现指纹伪装与真人行为模拟
- **无需额外开启代理、VPN**
- 网络访问可直接沿用本机 Edge 搭配 Ghelper 通路

### R4: 内容归档
- 网页采集获取的内容 → 统一交由 **jina-reader** 梳理排版
- 整理完毕后 → 同步归档至 **Obsidian** 知识库留存

### R5: 调试限制
- **chrome-devtools-mcp** 仅限用于本地调试测试场景
- **严禁**作为日常主力浏览工具使用

### R6: 精简原则
- 恪守**单主脑精简蒸馏架构**原则
- 杜绝随意新增多余工具与冗余调用流程
- 保持体系简洁高效

## 三、切换逻辑 (伪代码)

```python
def browse(url: str):
    # 默认主力
    result = browser_use.navigate(url)
    
    # 检测风控
    if detect_blocking(result):
        # 自动切换隐身
        cloak_launch(humanize=True)
        result = cloak.navigate(url)
    
    # 内容提取
    content = jina_reader.extract(result)
    
    # 归档
    obsidian.archive(content)
    
    return content

def detect_blocking(result) -> bool:
    triggers = [
        "Cloudflare", "Turnstile", "captcha", "CAPTCHA",
        "请证明你是人类", "verify you are human",
        "Access Denied", "403 Forbidden",
    ]
    return any(t in result.page_text for t in triggers)
```

## 四、禁止事项

| ❌ 禁止 | ✅ 正确做法 |
|---------|------------|
| 浏览器浏览用 chrome-devtools | 用 browser-use (主力) 或 CloakBrowser (隐身) |
| 遇到风控硬撞 | 自动切换 CloakBrowser |
| 采集内容直接用 | 先过 jina-reader 排版 |
| 随意新增工具 | 精简体系，现有够用 |
| 开代理连 CloakBrowser | 走本机 Edge+Ghelper 通路 |

## 五、工具矩阵

| MCP Server | 类型 | 用途 | 禁止 |
|-----------|------|------|:--:|
| `browser-use` | 主力 | 日常浏览 | — |
| `cloakbrowser` | 隐身 | 反检测 | — |
| `chrome-devtools` | 调试 | 本地测试 | ❌ 日常 |
| `firecrawl` | API | 批量抓取 | — |
| `jina-reader` | 提取 | 内容排版 | — |
| `tiantuan-vision` | 视觉 | 读图/OCR | — |
