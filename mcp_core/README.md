# Hermes MCP Core - 中枢指挥官

**版本**: 1.0.0  
**日期**: 2026-04-29  
**角色**: BenyAI 天团的中枢指挥官

---

## 一、定位与职责

### 1.1 角色定位

Hermes 是 BenyAI 天团的**中枢指挥官**，定位于：

```
┌─────────────────────────────────────────────────────┐
│                   BenyAI 天团                        │
│  ┌─────────────────────────────────────────────┐    │
│  │            Hermes MCP Core                   │    │
│  │         🚀 中枢指挥官 (Central Commander)    │    │
│  └─────────────────────────────────────────────┘    │
│     ↑            ↑            ↑            ↑       │
│   调度         记忆         成本         进化       │
│   权限         读取         追踪         联动       │
│     ↓            ↓            ↓            ↓       │
│  ┌─────┐    ┌─────┐    ┌─────┐    ┌─────────┐     │
│  │工具链│    │Hindsight│  │Tokscale│  │Self-Evolution│ │
│  └─────┘    └─────┘    └─────┘    └─────────┘     │
└─────────────────────────────────────────────────────┘
```

### 1.2 核心职责

| 职责 | 说明 | 权限级别 |
|------|------|---------|
| **任务调度** | 接收请求，智能分配工具 | ⭐⭐⭐⭐⭐ |
| **工具管控** | 接管所有工具调用权限 | ⭐⭐⭐⭐⭐ |
| **记忆读取** | 读取 Hindsight 场景数据 | ⭐⭐⭐⭐ |
| **成本追踪** | 读取 Tokscale 成本数据 | ⭐⭐⭐ |
| **自我进化** | 联动优化调度规则 | ⭐⭐⭐⭐ |

### 1.3 不执行的职责

- ❌ 不直接执行业务逻辑
- ❌ 不直接调用具体工具
- ❌ 不处理用户界面对话

---

## 二、核心模块

### 2.1 模块架构

```
hermes-mcp-core/
├── __init__.py              # 模块初始化
├── server.py                # MCP 服务端核心
├── dispatcher.py            # 三维调度引擎
├── tool_registry.py         # 工具注册表
├── conflict_manager.py      # 冲突管理
├── skill_chain.py           # 技能组合链
├── autonomous_learning.py    # 自主学习引擎
└── config/
    ├── mcp_config.yaml       # MCP 主配置
    └── tool_priorities.yaml  # 工具优先级
```

### 2.2 调度引擎 (Dispatcher)

**三维决策算法**:

```
综合分数 = (场景优先级 × 0.4) + (成本最优 × 0.3) + (效率最高 × 0.3)
```

**场景优先级**:
| 场景 | 优先级 |
|------|--------|
| 紧急查询 | 10 |
| 网页抓取 | 8 |
| 图像生成 | 7 |
| 文档处理 | 6 |
| 常规任务 | 5 |
| 自我进化 | 3 |

### 2.3 冲突管理 (ConflictManager)

**冲突矩阵**:
| 工具 | 冲突对象 |
|------|---------|
| Crawl4AI | Scrapling, Camoufox |
| Scrapling | Crawl4AI |
| Camoufox | Crawl4AI, Scrapling |

**降级策略**: 自动降级到轻量工具

### 2.4 技能组合链 (SkillChainExecutor)

**预定义组合**:
- `网页抓取转语音`: Jina Reader → Whisper
- `批量抓取转文档`: Crawl4AI → Marker
- `深度研究链`: Tavily → Jina → Scrapling

---

## 三、启动与配置

### 3.1 启动 MCP 服务

```bash
# 方式1: 直接运行
python c:/Users/Beny/.codebuddy/hermes/mcp_core/server.py

# 方式2: 通过 mcp.json 自动启动
# (已在 c:/Users/Beny/.codebuddy/mcp.json 中配置)
```

### 3.2 配置文件

**主配置**: `c:/Users/Beny/.codebuddy/hermes/config/mcp_config.yaml`
- MCP 服务设置
- 调度权重配置
- 冲突规则
- 自主学习设置

**工具配置**: `c:/Users/Beny/.codebuddy/hermes/config/tool_priorities.yaml`
- 工具优先级
- 场景推荐
- 成本追踪

---

## 四、调度日志

### 4.1 日志位置

```
c:/Users/Beny/.codebuddy/hermes/logs/scheduling_logs/
├── analysis_20260429_160000.json    # 分析结果
├── decision_20260429_160100.json     # 调度决策
└── ...
```

### 4.2 日志格式

```json
{
  "timestamp": "2026-04-29T16:01:00",
  "task": "search_ai_news",
  "scene": "紧急查询",
  "decision": {
    "selected_tool": "tavily_search",
    "confidence": 0.85,
    "reasoning": "高优先级适配场景「紧急查询」，成本合理",
    "alternative_tools": ["jina_reader", "duckduckgo_search"],
    "estimated_cost": 3,
    "estimated_time_ms": 1000
  },
  "result": {
    "success": true,
    "duration_ms": 950
  }
}
```

---

## 五、自主学习

### 5.1 学习机制

- **周期**: 每 24 小时
- **数据来源**: 调度日志
- **优化目标**: 最大化工具效能

### 5.2 遗传算法优化

```python
# 参数空间
{
  "priority_weight": 0.2-0.6,
  "cost_weight": 0.2-0.4,
  "efficiency_weight": 0.2-0.4
}

# 适应度函数
Fitness = 工具效能 + 场景适配 + 调度效率
```

### 5.3 自动适配

当检测到新工具时:
1. 自动扫描 `c:/Users/Beny/.codebuddy/skills/` 目录
2. 读取 `tools.py` 接口
3. 注册到工具注册表
4. 纳入调度体系

---

## 六、API 接口

### 6.1 MCP 标准接口

| 接口 | 说明 |
|------|------|
| `tools/list` | 列出所有可用工具 |
| `tools/call` | 调用指定工具 |

### 6.2 Hermes 扩展接口

| 接口 | 说明 |
|------|------|
| `hermes/status` | 获取调度状态 |
| `hermes/logs` | 获取调度日志 |
| `hermes/optimize` | 手动触发优化 |
| `hermes/chains` | 列出技能组合链 |

---

## 七、天团整合

### 7.1 天团架构

```
BenyAI天团
├── Blu 🔵          # 用户界面
├── BenyAgent 🔵    # 总控调度
├── Hermes 🔮       # 中枢指挥官 ← 本模块
├── HYDAgent 🏭    # 工厂生产
├── ContentAgent ✍️ # 内容运营
└── GloAgent 🌐    # 网站技术
```

### 7.2 协作流程

```
用户请求 → Blu/BenyAgent
    ↓
Hermes (调度决策)
    ↓
┌─────────────────────────────────────────┐
│ 1. 场景识别 → 2. 三维评分 → 3. 冲突检测 │
└─────────────────────────────────────────┘
    ↓
分配工具 → HYDAgent / ContentAgent / GloAgent
    ↓
执行结果 → Hermes (记录日志)
    ↓
自我进化 ← 分析 → 优化调度规则
```

---

## 八、故障排除

### 8.1 常见问题

| 问题 | 解决方案 |
|------|---------|
| 工具冲突 | 启用降级策略 |
| 调度低效 | 触发自主学习 |
| 新工具未识别 | 手动触发自动发现 |

### 8.2 日志分析

```bash
# 查看调度日志
ls c:/Users/Beny/.codebuddy/hermes/logs/scheduling_logs/

# 查看 MCP 服务日志
tail -f c:/Users/Beny/.codebuddy/hermes/logs/mcp_core.log
```

---

**状态**: ✅ 核心模块已完成  
**下一步**: 集成到 BenyAgent 进行测试

