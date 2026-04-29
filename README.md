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

| 角色 | 职责 |
|------|------|
| Blu | 主控路由，唯一职责是接收指令、分配任务 |
| Hermes | 调度核心，负责拆解分工、协调多 Agent |
| GloAgent | 外贸业务，处理询盘与网站维护 |
| FactoryAgent | 生产排产，管理产能与订单 |
| CodeAgent | 技术开发，负责代码与配置维护 |
| ObsidianAgent | 知识库归档，同步日志 |

## 许可证

MIT
