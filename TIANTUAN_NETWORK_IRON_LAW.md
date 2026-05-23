# 天团永久网络铁律 v2.0

> 生效日期: 2026-05-24 | 决策人: Beny | 修订: v1.0 → v2.0
>
> 事实基础: Ghelper 为 Edge 浏览器扩展，策略模式代理浏览器流量，不提供系统代理选项。

---

## 🔴 核心铁律

```
天团外网 = 双通道并行，各自分工，互不僭越：

  通道一: Edge 浏览器 + Ghelper → 所有浏览器流量
  通道二: 命令行工具 → 直连（GitHub 等间歇可通）
```

---

## 一、通路职责表

| 场景 | 通路 | 状态 |
|------|------|:--:|
| Edge 浏览海外站点 | Ghelper 扩展 | ✅ 稳定 |
| browser-use (CDP→Edge) | Ghelper 扩展 | ✅ 稳定 |
| CloakBrowser 反检测 | Ghelper 扩展 | ✅ 稳定 |
| Chrome DevTools 调试 | Ghelper 扩展 | ✅ 稳定 |
| firecrawl / serper MCP | Ghelper 扩展 | ✅ 稳定 |
| **git push/pull/clone** | **直连** | ⚠️ 间歇可通 |
| **pip install / npm install** | **直连** | ⚠️ 间歇可通 |
| **curl / PowerShell 外网请求** | **直连** | ⚠️ 间歇可通 |
| docker pull 海外镜像 | 国内镜像 | ✅ 稳定 |

---

## 二、排障序列（强制）

外网操作失败时：

```
1. Edge 浏览器能否打开 github.com？ → 能 → Ghelper 正常，问题在命令行侧
2. 操作是否为 git/pip/curl 等命令行工具？ → 是 → 间歇不可通，稍后重试
3. 操作是否为浏览器内？ → 是 → 检查 Ghelper 扩展状态
```

---

## 三、禁止事项

| ❌ 禁止 | 原因 |
|------|------|
| 安装独立 VPN | Ghelper 已覆盖浏览器，命令行不需要 |
| 新增代理工具 | 精简原则 |
| 手动配代理端口 | Ghelper 无系统代理模式，配了也无效 |
| @HM 面对 CLI 失败时反复尝试 | 间歇不通时等一等，不硬撞 |
| Git 全局加 `insteadof` 规则 | 2026-05-24 事故教训 |

---

## 四、Docker 镜像源

```json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://docker.1ms.run",
    "https://docker.xuanyuan.me",
    "https://hub.rat.dev",
    "https://dockerhub.icu"
  ]
}
```

---

## 五、事故记录

| 日期 | 事故 | 根因 | 教训 |
|------|------|------|------|
| 2026-05-24 | git push 失败，@HM 误判为"被墙" | Git `url.insteadof` 将 HTTPS 强转 SSH | 先查工具配置 |
| 2026-05-24 | CLI 工具间歇不通 | Ghelper 无系统代理模式 | 浏览器/CLI 分开看待 |

---

## 六、服务部署清单

| 服务 | 端口 | 状态 |
|------|:--:|:--:|
| Open Notebook | 5055/8502 | ✅ |
| Grafana | 3000 | ✅ |
| code-server | - | ⏸ P3 |

---

> **铁律 v2.0 终身锁定。接受 Ghelper 浏览器限定的现实，不折腾不僭越。**
