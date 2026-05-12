# 天团重生档案 v3.0 — 立地重生·全息备份

> 创建: 2026-05-13 00:00 | 版本: v3.0 | 完整度: 87/100
> 用途: 任何电脑 + 本档案 + 配套文件 → 天团完整体复活

---

## 零、重生条件（最低环境）

| 组件 | 要求 |
|------|------|
| 操作系统 | Windows / macOS / Linux |
| Python | ≥3.11 + pip |
| Git | ≥2.40 |
| Docker | ≥24 (可选，需VPN拉镜像) |
| CodeBuddy | 腾讯云 CodeBuddy IDE / CLI |
| Node.js | ≥20 (npx skills CLI) |
| 网络 | 可访问 api.hindsight.vectorize.io |

---

## 一、Beny 人格与初心（不可丢失）

### 1.1 创始初心

Beny 组建天团的目标：一个"1+N"架构的专项 Agent 团队，以主助手为协调中枢，覆盖惠州云鼎生产管理(HYD)、Glohst双站开发运营(GLO)、内容推广(CT)、网站运维(WM)和全栈开发兜底(CodeAgent)。

### 1.2 Beny 核心需求

1. **防失忆**: 任何新会话自动加载完整上下文（更新记忆 + Hindsight + Obsidian）
2. **单一接口**: 主助手是唯一与 Beny 对话的入口
3. **重生能力**: 任何 AI 读取重生档案后，可完整重建天团全部 Agent 及上下文
4. **纪律约束**: 不随意改变方案、不预判需求、不揣摩意图
5. **禁止反复试错**: 动手前先分析，单次目标最多1次复查

### 1.3 Beny 身份矩阵

| 身份 | 职责 |
|------|------|
| 云鼎厂长 | 惠州云鼎新材有限公司(HYD) 全面管理 |
| Glohst 创始人 | globalhst.com/glohst.com 双站平台 |
| AI Agent 架构师 | 天团"1+N"架构总设计师 |
| 最高决策人 | 所有重大技术/业务决策最终拍板 |

### 1.4 战略部署 V3.0（2026-05-12）

**四线战略:**
1. 云鼎厂长 — 生产管理 + 《16949/13485体系+生产管理系统》V1→V10
2. 双站开发/运营 — Glohst 热缩管全品类平台，5-10年被动收入
3. 视频计划 — 社媒推广(Glohst) + 天团视频主动收入
4. 个人成长 — AI Agent 时代综合能力提升

**四条桌腿**: G-APEX / DYL / HYD / HDY → 支撑 Glohst 平台生存
**核心理念**: "利他精神" — 邀请同行入驻，全品类覆盖 → "只有大家好才是真的好"

---

## 二、天团协议（宪章）

### 文件位置
`c:\Users\Beny\CodeBuddy\20260430112424\.tiantuan_protocol.md`

### 协议版本演进
- v1.0: 初始架构 (2026-05-05)
- v2.0: 1+N架构落地 + 通信规则 + 代码纪律
- v2.1: + §九记忆增强 + §十执行纪律 (2026-05-12)
- v3.0: + 审查引擎 v2.0 + 知识管道 v3.0 (2026-05-12)

### 核心协议内容（摘要）

**一、组织架构**: Beny→主助手→[记忆系统/质量引擎/知识档案]→[@HYD/@GL/@CT/@WM/Code]

**二、触发规则**: 7个Agent，7个.context.md档案

**三、审查引擎 v2.0**:
- 5红线: 不跳过/不忽视Critical/不搁置Important/不争论反馈/子任务必审查
- Cold-Context Review: 审查者不接触会话历史
- 3级严重度: Critical→Immediate / Important→Before Next / Minor→Later

**四、记忆机制**: 9层体系 (CodeBuddy→Hindsight→Obsidian→Hermes→GitHub→Hook→Review→Memory AI→Knowledge Pipe)

**五、通信规则**: send_message / 主助手唯一接口 / 协作调度纪律 / 三个不要

**九、记忆增强 v1.0**: 渐进式注入(Tier1/2/3) + AI压缩(DeepSeek V3) + 自动捕获

**十、执行纪律**: 6规则(R1-R6) + 4 Hooks(SessionStart/PreToolUse/PostToolUse/Stop)

---

## 三、记忆体系（9层）

### L1: CodeBuddy Native
- update_memory: 14条核心记忆 (每次会话自动加载)
- 关键IDs: 43531089(启动协议) / 57442251(纪律) / 12534926(记忆增强) / 22228580(管道)

### L2: Hindsight Cloud
- Bank: BenyAI | 163条记忆
- Controller: hermes-boyu-controller (唯一写入)
- 95% 记忆归属率
- MCP Server: `c:\Users\Beny\.codebuddy\hermes\hindsight_mcp_server.py`

### L3: Obsidian 地面真相
- Vault: `E:\Obsidian\天团知识库\` (12,504+ 文件)
- 架构决策: `架构决策/` (7篇)
- Hindsight快照: `Hindsight快照/` (9+篇)
- Agent清单: `天团\Agent清单.md`

### L4: Hermes 基础设施
- 目录: `c:\Users\Beny\.codebuddy\hermes\`
- 核心模块: 16个Python文件 (~5000行代码)
- 详见 §七

### L5: GitHub 版本控制
- Repo: `c:\Users\Beny\.codebuddy\hermes\` (git)
- Remote: `https://github.com/BenyAgent/hermes.git`
- 13 commits

### L6: 执行纪律 Hook
- 4 Scripts: `c:\Users\Beny\.codebuddy\hooks\tiantuan_*.py`
- 配置: `c:\Users\Beny\.codebuddy\settings.json`

### L7: 审查引擎 v2.0
- `tiantuan_review_engine.py` — 5红线 + Cold-Context + 自动触发
- 融合: requesting-code-review (Superpowers) + 语言指南

### L8: 记忆增强 v1.0
- `tiantuan_memory_enhancer.py` — ProgressiveContext + SessionDigester + AutoCapture

### L9: 知识多向管道
- `tiantuan_knowledge_pipeline.py` — P1-P6 Check-First协议
- 三层架构: Open Notebook(:5055) → Hindsight(云端) → Obsidian(地面)

---

## 四、Agent 体系

### 4.1 Agent 清单

| Agent | 领域 | 上下文档案 | 记忆ID |
|-------|------|----------|--------|
| HYDagent | 惠州云鼎热缩管 | `.hyd_context.md` | 93533057+96040452 |
| GLOagent | Glohst 双站开发 | `.glo_context.md` | 11924023 |
| ContentAgent | SEO/社媒/内容 | `.ct_context.md` | 61783305 |
| WMAgent | 网站运维 | `.wm_context.md` | 35542174 |
| CodeAgent | 全栈兜底 | `.code_context.md` | 89217069 |
| HermesAgent | 博导/审查/记忆 | `.hermes_context.md` | 97414793+66098209 |
| ObsidianAgent | 知识库归档 | `.obsidian_context.md` | 89779175 |

所有 `.context.md` 位于 `E:\BenyHYD\`

### 4.2 Agent 通信
- 工具: `send_message` | 主助手唯一Beny对话接口
- 调度: 不得跳级绕过指定Agent → HermesAgent监督

---

## 五、技能配置（11个已加载）

| # | Skill | 来源 | 位置 |
|---|-------|------|------|
| 1 | requesting-code-review | Superpowers | `~/.codebuddy/skills/requesting-code-review/` |
| 2 | claude-obsidian-skill | 5s10r2 | `~/.codebuddy/skills/obsidian-claude-code/` |
| 3 | mcp-builder | Anthropic官方 | `~/.codebuddy/skills/mcp-builder/` |
| 4 | obsidian-agent | CodeBuddy内置 | `~/.codebuddy/skills/obsidian-agent/` |
| 5 | frontend-design | CodeBuddy内置 | `~/.codebuddy/skills/frontend-design/` |
| 6 | planning-with-files-zh | CodeBuddy内置 | `~/.codebuddy/skills/planning-with-files-zh/` |
| 7 | ui-ux-pro-max | nextlevelbuilder | `~/.codebuddy/skills/ui-ux-pro-max/` |
| 8 | Impeccable | pbakaus 15.9K⭐ | `~/.codebuddy/skills/impeccable/` |
| 9 | Taste-skill | Leonxlnx 16.5K⭐ | `~/.codebuddy/skills/taste-skill/` |
| 10 | awesome-design-md | bergside | `~/.codebuddy/skills/awesome-design-md/` |
| 11 | brainstorming | CodeBuddy内置 | `~/.codebuddy/skills/brainstorming/` |

### 待机（Phase 2）

| # | Skill | 触发条件 |
|---|-------|---------|
| 12 | React Best Practices (Vercel) | React 项目启动 |
| 13 | 21st.dev + Cursor | HYD 前端选型确定 |
| 14 | Anthony Fu | Vite/Nuxt 选型确定 |

---

## 六、服务与工具

### 6.1 API 密钥

| 服务 | 环境变量 | 用途 |
|------|---------|------|
| 硅基流动 | `SILICONFLOW_API_KEY=sk-...` | AI压缩(DeepSeek V3) |
| Hindsight | 内置于 `hindsight_mcp_server.py` | 记忆云端 |
| GitHub | 待配置 PAT Token | hermes push |

### 6.2 MCP 服务

| MCP | 配置 |
|-----|------|
| hindsight-tiantuan | `hindsight_mcp_server.py` (stdio) |
| firecrawl-mcp | FireCrawl API Key: `fc-037a...` |
| chrome-devtools-mcp | Browser automation |

### 6.3 Docker 服务（需VPN）

| 服务 | 端口 | 命令 |
|------|:--:|------|
| Open Notebook | 5055 | `cd E:\BenyHYD\open-notebook && docker compose up -d` |
| Grafana | 3000 | `docker run -d -p 3000:3000 grafana/grafana` |

### 6.4 仪表盘

| 面板 | URL |
|------|-----|
| 天团记忆中枢 | `http://localhost:8377/tiantuan_dashboard.html` |
| Grafana (待VPN) | `http://localhost:3000` |
| Open Notebook (待VPN) | `http://localhost:5055` |

---

## 七、核心代码清单

### 天团自建引擎（4个）

| 文件 | 行数 | 功能 |
|------|:--:|------|
| `tiantuan_memory_enhancer.py` | ~640 | 渐进注入 + AI压缩 + 自动捕获 |
| `tiantuan_memory_ops.py` | ~530 | G1+G5+G6 记忆运维 |
| `tiantuan_quality_engine.py` | ~460 | G8+G9+G12 质量引擎 |
| `tiantuan_review_engine.py` | ~460 | 审查引擎 v2.0 |

### 知识管道

| 文件 | 功能 |
|------|------|
| `tiantuan_knowledge_pipeline.py` | P1-P6 多向管道 Check-First协议 |

### Hermes 基础设施

| 文件 | 功能 |
|------|------|
| `hermes_memory_hub.py` | 博导记忆中枢 v3.0 |
| `hermes_memory_manager.py` | 仪表盘/健康/清理 |
| `hermes_hindsight_client.py` | Hindsight API 客户端 |
| `hermes_reflect_cli.py` | 自动反思 |
| `hindsight_obsidian_sync.py` | Hindsight ↔ Obsidian 同步 |
| `hindsight_mcp_server.py` | MCP 服务端 |
| `session_bootstrap.py` | 会话启动加载 |
| `agent_memory_proxy.py` | Agent 记忆代理 |

### Hooks

| 文件 | Hook事件 |
|------|---------|
| `tiantuan_session_start.py` | SessionStart |
| `tiantuan_pre_tool.py` | PreToolUse |
| `tiantuan_post_tool.py` | PostToolUse |
| `tiantuan_stop.py` | Stop |

### 配置

| 文件 | 路径 |
|------|------|
| CodeBuddy Settings | `~/.codebuddy/settings.json` |
| Hooks 配置 | 同上 `hooks` 字段 |
| Docker Compose | `E:\BenyHYD\open-notebook\docker-compose.yml` |
| .env | `E:\BenyHYD\open-notebook\.env` |
| models.json | `~/.codebuddy/models.json` |

---

## 八、重生步骤

### Step 1: 环境准备（5分钟）

```bash
# Python ≥3.11
python --version

# Git
git --version

# CodeBuddy IDE 安装
# 从 https://copilot.tencent.com 下载安装

# Node.js ≥20 (for npx skills)
node --version

# Docker Desktop (可选)
docker --version
```

### Step 2: 文件还原（2分钟）

```bash
# 克隆或拷贝以下目录结构:
~/.codebuddy/
  ├── hermes/          # 核心代码 (16 Python文件)
  ├── hooks/           # Hook脚本 (4个)
  ├── skills/          # 技能文件 (11个SKILL.md)
  ├── settings.json    # CodeBuddy配置+钩子
  └── models.json      # 模型配置

# Agent上下文:
E:\BenyHYD\
  ├── .hyd_context.md
  ├── .glo_context.md
  ├── .ct_context.md
  ├── .wm_context.md
  ├── .code_context.md
  ├── .hermes_context.md
  └── .obsidian_context.md

# 天团协议:
c:\Users\Beny\CodeBuddy\20260430112424\.tiantuan_protocol.md

# Obsidian知识库 (可选但推荐):
E:\Obsidian\天团知识库\

# Docker配置:
E:\BenyHYD\open-notebook\docker-compose.yml
E:\BenyHYD\open-notebook\.env
```

### Step 3: 环境变量（1分钟）

```powershell
# 硅基流动 API
setx SILICONFLOW_API_KEY "sk-qjekcuxlqgjmdzyvbiwwgtlkvzxcaxwcsllxfzbeobiqayii"

# Hindsight 密钥 (内置于 hindsight_mcp_server.py)

# GitHub Token (待配置)
```

### Step 4: 验证重生（2分钟）

```bash
# 测试记忆系统
python ~/.codebuddy/hermes/tiantuan_knowledge_pipeline.py health

# 测试仪表盘
python -m http.server 8377 -d ~/.codebuddy/hermes
# 打开 http://localhost:8377/tiantuan_dashboard.html

# Git 恢复 (如有)
cd ~/.codebuddy/hermes
git log --oneline -5
```

### Step 5: Docker 服务（VPN后）

```bash
# Grafana
docker run -d --name tiantuan-grafana -p 3000:3000 --restart unless-stopped grafana/grafana

# Open Notebook
cd E:\BenyHYD\open-notebook
docker compose up -d
```

---

## 九、技术选型决策记录

| 决策 | 日期 | 内容 |
|------|------|------|
| 不配 claude-mem | 05-12 | 自建记忆增强系统 |
| 配 planning-with-files | 05-12 | 取其纪律(Hook)而非文件 |
| 配 mcp-builder | 05-12 | Anthropic官方，等综合审计 |
| 配 open-notebook | 05-12 | 研究资料管理层 |
| 不配 React BP (暂) | 05-12 | 等React项目 |
| 配 claude-obsidian | 05-12 | @OB Smart Librarian增强 |
| 黄金三角 | 05-12 | Grafana+ECharts+ThingJS |
| Phase 0 四件套 | 05-12 | ui-ux-pro-max+Impeccable+Taste+Design-MD |
| 不配 21st.dev (暂) | 05-12 | Phase 2 等HYD React选型 |

---

## 十、重生验证清单

- [ ] Python 可运行 `session_bootstrap.py`
- [ ] Hindsight MCP 可连接 (health check)
- [ ] Obsidian vault 路径 `E:\Obsidian\天团知识库\` 存在
- [ ] 仪表盘 `localhost:8377` 可访问
- [ ] Git repo 有13+ commits
- [ ] 11个 Skill SKILL.md 文件均在
- [ ] 环境变量 `SILICONFLOW_API_KEY` 已设置
- [ ] `.tiantuan_protocol.md` 协议可读

---

> **天团成立日**: 2026-05-05 | **完整备份日**: 2026-05-13
> **下一次审计**: 部署 Open Notebook + Grafana 后
> **重生用时**: ≤10分钟
