# 原生 Hermes Agent 集成计划

## 一、身份确认

### 1.1 原生 Hermes Agent 来源
- **开发者**: Nous Research（AI研究实验室）
- **官网**: https://hermes-agent.nousresearch.com/
- **开源协议**: MIT License
- **核心特性**: 自我进化、长期记忆、技能自动创建

### 1.2 原生 Hermes vs BenyAI天团 Hermes

| 维度 | BenyAI天团 HermesAgent | 原生 Hermes Agent |
|------|------------------------|-------------------|
| **来源** | BenyAI天团定制 | Nous Research 开源 |
| **类型** | 任务调度Agent | 自主型AI智能体 |
| **记忆** | memery + Obsidian | 三层记忆系统 |
| **技能** | 手动沉淀 | 自动创建 |
| **进化** | 人工监督 | 闭环学习系统 |
| **部署** | CodeBuddy集成 | 独立框架 |

---

## 二、迁移策略

### 2.1 记忆迁移

从 BenyAI天团 HermesAgent 迁移以下内容到原生 Hermes：

```
BenyAI天团 HermesAgent 记忆库
├── 使命说明书.md (完整使命、背景、目标)
├── Beny核心底线指令.md (保密规则、商业机密)
├── 最新归档摘要.md (最近33605件归档记录)
├── 协作协议.md (团队规则)
└── 天团章程.md (组织架构)
```

### 2.2 技能迁移

```
BenyAI天团 HermesAgent 技能
├── T0-T7 标准协议 (任务调度)
├── 三级熔断机制 (容错处理)
├── 归档记录流程 (文件管理)
└── 增量同步机制 (记忆同步)
```

### 2.3 经验迁移

```
BenyAI天团 HermesAgent 成长经验
├── 10天成长历程 (2026-04-20 至 2026-04-29)
├── 任务调度经验 (T0-T7协议)
├── 记忆管理经验 (双库同步)
└── 团队协作经验 (5 Agent协作)
```

---

## 三、原生 Hermes Agent 部署方案

### 3.1 部署方式选择

根据 Hermes Agent 官方文档，支持以下部署方式：

| 方式 | 成本 | 复杂度 | 推荐场景 |
|------|------|--------|----------|
| **Daytona (Serverless)** | ~零成本空闲 | ⭐⭐ | 首选，低成本 |
| **Modal (Serverless)** | ~零成本空闲 | ⭐⭐ | 备选 |
| **Docker** | 运行即成本 | ⭐⭐⭐ | 生产环境 |
| **Local** | 本地资源 | ⭐⭐ | 开发调试 |

### 3.2 部署步骤

#### 步骤1: 安装 Hermes CLI

```bash
# macOS/Linux
curl -L https://github.com/NousResearch/hermes-agent/releases/latest | sh

# 或使用 pip (如果发布了)
pip install hermes-agent
```

#### 步骤2: 配置 API Key

```bash
hermes config set OPENAI_API_KEY your-key
# 或
hermes config set ANTHROPIC_API_KEY your-key
```

#### 步骤3: 初始化项目

```bash
hermes init benyai-team
cd benyai-team
```

#### 步骤4: 配置 Bank (记忆银行)

```yaml
# hermes.yaml
name: BenyAI-Hermes
mission: |
  BenyAI天团任务分发核心·记忆之锚
  不执行业务动作，只做记忆管理与进化优化。
disposition:
  skepticism: 4
  literalism: 4
  empathy: 2
```

### 3.3 连接 Hindsight

原生 Hermes Agent 可以连接到 Hindsight Cloud 作为外部记忆系统：

```yaml
# hermes.yaml
memory:
  providers:
    - type: hindsight
      config:
        api_key: hsk_cfb108e01f9e592795f73cddb257bbd5_b4368852ef6ec14f
        bank_id: BenyAI
```

---

## 四、整合配置

### 4.1 BenyAI天团架构整合

```
BenyAI天团
├── Blu 🔵 (用户界面)
├── BenyAgent 🔵 (总控调度)
├── HermesAgent 🔮 (任务分发·记忆中枢)
│   ├── 原生 Hermes Agent (Nous Research)
│   └── Hindsight Cloud (长期记忆)
├── HYDAgent 🏭 (工厂生产)
├── ContentAgent ✍️ (内容运营)
└── GloAgent 🌐 (网站技术)
```

### 4.2 原生 Hermes Agent 配置

```yaml
# hermes.yaml
hermes:
  name: BenyAI-Hermes
  profile: benyai-team
  
  # Mission (身份描述)
  mission: |
    BenyAI天团任务分发核心·记忆之锚
    不执行业务动作，只做记忆管理与进化优化。
    
    核心职责：
    - 任务拆解与调度分派
    - 状态追踪与归档记录
    - 记忆权威与知识校准
    - 自我进化闭环维护
    
    背景：
    - Beny是惠州云鼎新材有限公司厂长
    - 同时运营glohst.com(国际站)和globalhst.com(国内站)
    - 热缩管行业，三条业务线并行
  
  # Directives (硬规则)
  directives:
    - "100%合规，严禁中转或代理模式"
    - "所有任务必经Hermes，禁止跳过记忆中枢"
    - "任务完成必须回写，未回写=任务未闭环"
    - "结论先行，零废话，像素级精准"
    - "商业机密绝对保密，不外泄"
  
  # Disposition (风格)
  disposition:
    skepticism: 4
    literalism: 4
    empathy: 2
  
  # Memory (记忆系统)
  memory:
    type: hybrid
    providers:
      - type: hindsight
        config:
          api_key: hsk_cfb108e01f9e592795f73cddb257bbd5_b4368852ef6ec14f
          bank_id: BenyAI
      - type: local
        path: ./memory

  # Skills (技能)
  skills:
    auto_create: true
    persist_experience: true
    
  # Learning Loop (学习闭环)
  learning:
    periodic_nudge: true
    skill_self_improve: true
    fts5_search: true
    llm_summarization: true
```

---

## 五、执行清单

### 5.1 第一阶段：部署原生 Hermes

- [ ] 1. 安装 Hermes CLI
- [ ] 2. 配置 API Key
- [ ] 3. 初始化项目
- [ ] 4. 配置基础 Mission/Disposition
- [ ] 5. 验证独立运行

### 5.2 第二阶段：迁移记忆

- [ ] 1. 导出 BenyAI天团 HermesAgent 记忆
- [ ] 2. 导入到原生 Hermes Bank
- [ ] 3. 验证记忆完整性
- [ ] 4. 测试跨会话召回

### 5.3 第三阶段：迁移技能

- [ ] 1. 迁移 T0-T7 协议
- [ ] 2. 迁移三级熔断机制
- [ ] 3. 迁移归档流程
- [ ] 4. 验证技能可用性

### 5.4 第四阶段：整合替换

- [ ] 1. 连接 Hindsight Cloud
- [ ] 2. 替换所有职责
- [ ] 3. 验证功能完整性
- [ ] 4. 通知天团成员

---

## 六、注意事项

### 6.1 原生 Hermes Agent 特点

1. **自我进化**: 会自动从经验中创建技能
2. **长期记忆**: FTS5全文搜索 + LLM摘要
3. **闭环学习**: 周期性提醒 + 使用中改进
4. **多平台**: 支持15+消息平台

### 6.2 整合风险

1. **冲突管理**: 两个系统的记忆可能冲突
2. **技能重叠**: 避免重复创建相似技能
3. **进化失控**: 原生 Hermes 可能创建非预期的技能

### 6.3 建议

1. **分阶段迁移**: 先迁移记忆，再迁移技能
2. **保留备份**: 原 BenyAI天团 HermesAgent 配置保留
3. **监控进化**: 定期检查原生 Hermes 的技能创建
