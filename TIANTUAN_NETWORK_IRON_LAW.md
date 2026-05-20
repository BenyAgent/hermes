# 天团永久网络铁律 v1.0

> 生效日期: 2026-05-20 | 决策人: Beny

## 核心铁律

**本机首选 Edge 搭配 Ghelper，就是天团专属全域外网通路，全程替代独立 VPN。**

## 执行细则

### 1. 外网拉取
- 所有外网拉取镜像、下载依赖、拉取开源项目资源，统一走此通路
- Docker: 配置 registry-mirrors 国内镜像（daocloud/1ms/xuanyuan/rat/dockerhub-icu）
- 首次拉取完成后立即关闭代理

### 2. 日常运行
- 服务部署完成后立即关闭系统代理
- 日常运行全程本地离线
- 无需额外架设任何代理工具

### 3. 禁止事项
- ❌ 不得安装独立 VPN 客户端
- ❌ 不得在未拉取镜像时开启系统代理
- ❌ 不得新增代理工具

### 4. Docker 镜像源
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

## 服务部署清单

| 服务 | 端口 | 状态 | 用途 |
|------|:--:|:--:|------|
| Open Notebook | 5055/8502 | ✅ | 知识文档在线工作台 |
| Grafana | 3000 | ✅ | 业务数据监控大屏 |
| code-server | - | ⏸ | 远程跨设备运维窗口 (P3) |
