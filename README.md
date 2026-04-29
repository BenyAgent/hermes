# Hermes CLI - BenyAI 天团调度核心

> 多 Agent 协作框架，支持 Profile 隔离实例

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
# 列出所有 Profile
hermes profile list

# 创建新 Profile
hermes profile create <name> --description "<description>"

# 切换当前 Profile
hermes profile use <name>

# 查看当前 Profile
hermes profile current

# 配置 Profile 规则
hermes config set soul "<your-rules>"

# 获取配置
hermes config get soul
```

## 天团角色

| 编号 | Agent 名称 | 缩写 | 定位 |
|------|-----------|------|------|
| 0 | Blu | BL | AI 数字替身，任务唯一入口 |
| 1 | BenyAgent | BA | 天团总裁/CEO，最高决策 |
| 2 | CodeAgent | CD | 全栈技术工程师 |
| 3 | HermesAgent | HM | 协作中枢/调度引擎/进化导师 |
| 4 | HYDAgent | HYD | 生产厂长，生产管理专责 |
| 5 | GloAgent | GL | 工业部长，外贸网站开发 |
| 6 | ContentAgent | CT | 宣传部长，内容专责 |
| 7 | WmAgent | WM | 秘书处长，运维部署专责 |
| 8 | ObsidianAgent | OB | 知识库归档，记忆库管理 |

## 许可证

MIT
