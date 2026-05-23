# 天团永久网络铁律 v2.0

> 生效日期: 2026-05-24 | 决策人: Beny | 修订: v1.0 → v2.0 (加固)
> 
> **上次事故**: 2026-05-24，@HM 面对 git push 失败误判为网络问题，实际是 Git 配置错误。Ghelper 全局代理全程正常。

---

## 🔴 核心铁律（一字不可改）

```
天团唯一外网出口 = Edge 浏览器 + Ghelper 全局代理
此通路全覆盖，全程替代独立 VPN、替代一切代理工具
```

---

## 一、通路覆盖清单

**以下所有操作，统一走 Edge + Ghelper 通路，不例外、不加码、不另搞**：

| 类别 | 操作 | 通路 |
|------|------|:--:|
| 浏览器 | Edge 浏览海外站点 | Ghelper ✅ |
| 浏览器 | browser-use (CDP 操控 Edge) | Ghelper ✅ |
| 浏览器 | CloakBrowser (隐身反检测) | Ghelper ✅ |
| Git | `git clone/pull/push` GitHub | Ghelper ✅ |
| Git | `git clone` 任意海外仓库 | Ghelper ✅ |
| 包管理 | `pip install` / `npm install` | Ghelper ✅ |
| Docker | `docker pull` 海外镜像 | 国内镜像优先，Ghelper 备选 |
| API | `curl` / `Invoke-WebRequest` 海外 API | Ghelper ✅ |
| MCP | firecrawl / serper 等外网 API | Ghelper ✅ |
| 其他 | 一切需要外网的命令行工具 | Ghelper ✅ |

---

## 二、@HM 排障铁律（强制执行）

### 网络故障诊断序列

当任何外网操作失败时，**必须按以下顺序排查，禁止跳步**：

```
步骤1: Ghelper 是否开启？是否全局代理模式？
         ↓ 是
步骤2: 目标 URL 是否可在 Edge 浏览器中正常打开？
         ↓ 是，但命令行不通
步骤3: 检查具体工具的配置（Git config、pip config、npm config...）
         ↓
步骤4: 如果上述都排除，才可能是 Ghelper 本身的问题
```

**❌ 绝对禁止**：
- 跳过步骤1-3 直接建议"开 VPN"
- 尝试配置手动代理端口（7890/10809/等）
- 建议安装任何新代理工具
- 以"被墙了"作为第一结论

---

## 三、禁止事项（终身锁定）

| ❌ 永久禁止 | 说明 |
|------|------|
| 安装独立 VPN 客户端 | Ghelper 已全覆盖 |
| 新增任何代理工具 | 精简，一个就够了 |
| 建议手动配置代理端口 | 不需要，Ghelper 全局代理接管 |
| @HM 排障时第一反应说"被墙" | 先走排障序列前三步 |
| 在 Git 全局配置中添加 `insteadof` 规则 | 历史教训：2026-05-24 事故根因 |

---

## 四、Git 外网操作规范

```
前提: Ghelper 全局代理已开启（Beny 侧日常保持）
```

- **HTTPS 直连**: `git clone/pull/push https://github.com/...` 直接走 Ghelper
- **禁止 SSH**: 不配置 SSH key，不使用 `git@github.com:` 格式
- **禁止 insteadof**: 全局 gitconfig 中不得添加 `url.*.insteadof` 规则
- **凭证**: 使用 Git Credential Manager (Windows 自带)，首次 push 弹窗登录

---

## 五、Docker 镜像源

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

Docker 拉取优先走国内镜像，降低对 Ghelper 的依赖。

---

## 六、事故记录

| 日期 | 事故 | 根因 | 教训 |
|------|------|------|------|
| 2026-05-24 | git push 连续失败，@HM 误判为"被墙/代理未开" | Git 全局 `url.insteadof` 将 HTTPS 强转 SSH，SSH 无密钥 | **先查工具配置，再查网络** |

---

## 七、服务部署清单

| 服务 | 端口 | 状态 | 用途 |
|------|:--:|:--:|------|
| Open Notebook | 5055/8502 | ✅ | 知识文档在线工作台 |
| Grafana | 3000 | ✅ | 业务数据监控大屏 |
| code-server | - | ⏸ | 远程跨设备运维窗口 (P3) |

---

> **铁律 v2.0 终身锁定。@HM 必须将 §二排障序列作为本能反应。**
