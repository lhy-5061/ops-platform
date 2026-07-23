# Ops Platform 项目状态

> 最后更新：2026-07-21
> 当前阶段：阶段 2——MiniOps Web 服务与 Docker 容器化
> 当前版本：`ops-platform-api v0.1.0`
> 总体状态：进行中

## 1. 项目目标

本项目用于搭建一套面向运维/SRE 校招与实习展示的综合实践平台。项目以轻量级运维工单管理系统作为业务主体，通过真实业务流量和故障场景，逐步集成以下能力：

- Ansible 自动化配置与部署；
- Docker 应用容器化；
- MySQL 数据持久化；
- Redis 缓存、临时数据及限流支持；
- Prometheus、Grafana 和 Alertmanager 监控告警；
- Filebeat、Logstash、Elasticsearch 和 Kibana 日志采集与分析；
- Nginx 和 Keepalived 负载均衡及高可用；
- 后续扩展 Kubernetes 副本、自愈和滚动更新能力；
- 配套 Runbook、故障复盘和项目文档。

最终日志方案确定为 ELK，不使用 Loki 作为最终日志系统。

## 2. 当前总体架构

```text
Windows 11
└── WSL2 Ubuntu 24.04
    ├── 项目源码与 Git 仓库：~/ops-platform
    ├── Ansible 控制节点
    └── SSH 管理 VMware 虚拟机

VMware 虚拟机
├── app-server（192.168.210.10）
│   ├── Docker Engine
│   └── ops-platform-api:0.1.0
└── ops-server
    ├── MySQL（待部署）
    ├── Redis（待部署）
    ├── Prometheus / Grafana / Alertmanager（待部署）
    └── Elasticsearch / Logstash / Kibana（待部署）
```

说明：

- WSL Ubuntu 负责代码维护、Git 管理和 Ansible 控制，不承担正式业务容器运行；
- app-server 负责运行 Flask/Gunicorn API 服务；
- ops-server 后续负责数据库、缓存、监控和日志等支撑服务；
- 高可用阶段将根据新增节点情况部署 Nginx、Keepalived 和多应用实例。

## 3. 阶段进度总览

| 阶段 | 主要内容 | 当前状态 | 完成度 |
| --- | --- | --- | --- |
| 阶段 1 | WSL、VMware、SSH、Ansible 控制基础 | 已完成 | 100% |
| 阶段 2 | Flask 应用、Docker 镜像与容器化运行 | 进行中 | 约 60% |
| 阶段 3 | 工单管理系统与 MySQL 数据持久化 | 未开始 | 0% |
| 阶段 4 | Redis 缓存与应用能力增强 | 未开始 | 0% |
| 阶段 5 | Prometheus、Grafana、Alertmanager | 未开始 | 0% |
| 阶段 6 | Filebeat、Logstash、Elasticsearch、Kibana | 未开始 | 0% |
| 阶段 7 | Nginx、Keepalived 与服务高可用 | 未开始 | 0% |
| 阶段 8 | 故障演练、Runbook、复盘与项目验收 | 未开始 | 0% |
| 扩展阶段 | Kubernetes 部署、自愈与滚动更新 | 规划中 | 0% |

> 完成度用于表示当前实施进度，不代表各阶段工作量完全相同。

## 4. 已完成内容

### 4.1 基础环境

- Windows 11 已启用 WSL2 和虚拟化相关功能；
- WSL2 Ubuntu 24.04 LTS 已安装并可正常使用；
- VMware Ubuntu 24.04 业务虚拟机已创建；
- app-server 根逻辑卷已扩容并通过 `df -h` 验证；
- WSL 到 app-server 网络连通正常；
- WSL 到 app-server 的 SSH 密钥免密登录已完成；
- WSL 中的 `~/ops-platform` 项目目录结构已创建。

### 4.2 Ansible 基础

- 已创建 `ansible.cfg`、inventory、group variables、playbooks 和 roles 基础结构；
- 已完成 Ansible 到 app-server 的连接验证；
- 已完善 `docker_engine` Role；
- 已使用 `install_docker.yml --limit app-server` 执行 Docker Engine 安装与验证；
- 已验证 Docker 仓库签名密钥检查逻辑；
- 已确认 `stat`、`register` 和 `when` 条件能够支持幂等执行。

### 4.3 Flask 应用基础

- 已创建 Flask API 基础项目；
- 已配置 Gunicorn 作为生产级 WSGI 服务；
- 已保留以下基础运维接口：

| 接口 | 作用 | 当前状态 |
| --- | --- | --- |
| `/` | 返回应用基础信息 | 已验证 |
| `/healthz` | 存活检查 | 已验证 |
| `/readyz` | 就绪检查 | 已验证 |
| `/api/version` | 返回应用版本 | 已验证 |

- 已完成 Flask 配置拆分，并通过环境变量注入应用名称和版本配置；
- 已加入 `PyMySQL==1.1.1`，为后续连接 MySQL 做准备；
- 已完成 Python 源码语法检查。

### 4.4 Docker 容器化

- 基础镜像 `python:3.12.13-slim-bookworm` 已成功获取；
- Flask、Gunicorn 及相关 Python 依赖已成功安装；
- Dockerfile 已使用非 root 用户 `appuser` 运行应用；
- Dockerfile 已配置 `/healthz` 健康检查；
- app-server 构建目录已确认为 `/home/opsadmin/ops-platform-build`；
- 已成功构建镜像 `ops-platform-api:0.1.0`；
- 已成功启动同名容器，并映射宿主机端口 `5000` 到容器端口 `5000`；
- Docker 健康状态已达到 `healthy`；
- app-server 本机与 WSL 跨主机访问均已验证通过。

## 5. 当前部署基线

| 项目 | 当前值 |
| --- | --- |
| 目标服务器 | `app-server` |
| 服务器地址 | `192.168.210.10` |
| 镜像名称 | `ops-platform-api:0.1.0` |
| 镜像 ID | `28fce1f7f391` |
| 容器名称 | `ops-platform-api` |
| 容器 ID | `99fceb7dd35c` |
| 端口映射 | `5000:5000` |
| Web 框架 | Flask 3.1.3 |
| WSGI 服务 | Gunicorn 26.0.0 |
| MySQL 驱动 | PyMySQL 1.1.1 |
| 容器状态 | `Up (healthy)` |
| 当前版本定位 | 容器化部署验证版 |

当前已经打通的访问链路：

```text
WSL Ubuntu
  → VMware 虚拟网络
  → app-server:5000
  → Docker 端口映射
  → Gunicorn
  → Flask
```

## 6. 当前验收结果

| 验收项 | 结果 | 说明 |
| --- | --- | --- |
| Docker Engine 自动化安装 | 通过 | 已在 app-server 执行 |
| Python 基础镜像获取 | 通过 | `python:3.12.13-slim-bookworm` |
| 应用镜像构建 | 通过 | `ops-platform-api:0.1.0` |
| 容器启动 | 通过 | 后台运行正常 |
| Docker 健康检查 | 通过 | 状态为 `healthy` |
| app-server 本机访问 | 通过 | `/healthz` 返回 HTTP 200 |
| WSL 跨主机访问 | 通过 | 四个基础接口均返回 HTTP 200 |
| Windows 宿主机访问 | 待验证 | 尚未记录 Windows CMD 验收结果 |
| 工单业务接口 | 未开始 | 计划在 `v0.2.0` 开发 |
| MySQL 持久化 | 未开始 | 驱动已准备，服务尚未部署 |

## 7. 当前版本定位

`ops-platform-api v0.1.0` 仅用于验证以下工程链路：

```text
源码
  → Docker 镜像构建
  → Gunicorn 启动
  → Flask 对外提供服务
  → 健康检查
  → 跨主机访问
```

该版本不是最终业务系统。当前几个基础接口会继续保留，后续用于：

- Docker 健康检查；
- Nginx upstream 健康判断；
- Prometheus 服务可用性监控；
- Kubernetes liveness 和 readiness 探针；
- 发布验证和故障排查。

## 8. 下一版本：工单管理系统 `v0.2.0`

### 8.1 业务范围

下一版本将在现有 Flask 项目上开发轻量级运维工单管理系统，拟包含：

- 创建工单；
- 查询工单列表和详情；
- 修改与删除工单；
- 工单状态流转；
- P1～P4 优先级；
- 负责人指派；
- 创建时间、更新时间和处理记录；
- 工单操作日志；
- MySQL 数据持久化。

### 8.2 计划接口

```text
POST   /api/tickets
GET    /api/tickets
GET    /api/tickets/<id>
PUT    /api/tickets/<id>
DELETE /api/tickets/<id>
PATCH  /api/tickets/<id>/status
```

### 8.3 计划状态流转

```text
待处理（open）
  → 处理中（in_progress）
  → 已解决（resolved）
  → 已关闭（closed）
```

异常或信息不足时允许从“处理中”退回“待处理”；关闭后的工单原则上不再直接修改，后续可根据实际需求增加重新打开能力。

## 9. 进行中与待办事项

### 9.1 当前优先级 P0

1. 使用 Windows CMD 验证宿主机到 `192.168.210.10:5000` 的访问；
2. 定稿工单数据模型、状态约束和 API 返回格式；
3. 调整 Flask 项目目录，为工单模块、配置、数据库和测试代码分层；
4. 在现有代码基础上开始 `v0.2.0` 工单接口开发；
5. 复核并定稿 `compose.yaml`，确保 app-server 只编排 API 服务。

### 9.2 下一优先级 P1

1. 在 ops-server 部署 MySQL；
2. 创建应用数据库、业务用户和最小权限；
3. 配置 app-server 容器连接远程 MySQL；
4. 增加数据库迁移与初始化机制；
5. 将 `/readyz` 改造为包含数据库连通性的就绪检查；
6. 为工单 CRUD 和状态流转增加自动化测试；
7. 使用 Ansible 自动化完成应用发布和配置更新。

### 9.3 后续优先级 P2

1. 部署 Redis 并接入缓存或限流场景；
2. 暴露 Prometheus 应用指标；
3. 部署 Grafana 仪表盘和 Alertmanager 告警；
4. 接入 Filebeat、Logstash、Elasticsearch 和 Kibana；
5. 建立结构化访问日志、错误日志和工单审计日志；
6. 部署 Nginx、多应用实例和 Keepalived；
7. 完成故障演练、Runbook 与 Postmortem；
8. 评估并实施 Kubernetes 扩展阶段。

## 10. 当前风险与注意事项

| 风险或问题 | 影响 | 当前处理方式 |
| --- | --- | --- |
| 当前后端业务过于简单 | 难以体现数据库、缓存、监控和日志价值 | `v0.2.0` 升级为工单管理系统 |
| WSL 未安装 Docker | 无法在 WSL 本机执行 Compose 验证 | Docker 构建和运行统一放在 app-server |
| WSL 源码与服务器构建目录不同 | 可能误查目录或重复复制源码 | 固定 WSL 源码目录和 app-server 构建目录 |
| 应用目前使用手工 `docker run` | 不利于可重复发布和配置维护 | 下一步定稿 Compose，并纳入 Ansible |
| MySQL、Redis 尚未部署 | 工单数据无法持久化，支撑功能未形成 | 先完成数据模型，再在 ops-server 部署 |
| 仅有一个应用实例 | 暂不具备高可用能力 | 后续增加实例、Nginx 和 Keepalived |
| Windows 访问尚未留存验收记录 | 宿主机访问链路未完全闭环 | 使用 Windows CMD 补充验证 |

## 11. 仓库与文档维护要求

当前 WSL Git 仓库：

```text
~/ops-platform
```

项目文档至少应持续维护：

| 文档 | 用途 | 更新时机 |
| --- | --- | --- |
| `docs/PROJECT_STATUS.md` | 项目总体阶段、当前基线和待办 | 每个工作日结束或里程碑变化后 |
| `docs/DAILY_LOG.md` | 当日操作、问题、结果和下一步 | 每次实施结束后 |
| `README.md` | 项目介绍、架构、启动方式和展示入口 | 架构或使用方式发生变化时 |
| `sre/runbooks/` | 故障处理手册 | 新增服务或完成故障演练后 |
| `sre/postmortems/` | 故障复盘 | 每次正式故障演练后 |

维护原则：

- 只有实际执行并验收通过的内容才能标记为“已完成”；
- 已写代码但未运行验证的内容标记为“进行中”或“待验证”；
- 计划中的工单、MySQL、Redis、监控、ELK 和高可用不得提前计入成果；
- 每次版本、镜像、容器、端口或服务器信息变化后更新部署基线；
- `PROJECT_STATUS.md` 记录总体状态，`DAILY_LOG.md` 记录当天过程，两者不能相互替代。

## 12. 最近一次状态结论

截至 2026-07-21：

1. 基础环境、SSH 免密和 Ansible 纳管已经完成；
2. Docker Engine 已在 app-server 上完成自动化安装和验证；
3. `ops-platform-api:0.1.0` 已成功构建并以健康状态运行；
4. app-server 本机和 WSL 跨主机访问已经通过；
5. 当前版本只完成容器化部署链路验证；
6. 下一主线任务是开发 `v0.2.0` 运维工单管理系统并接入 MySQL；
7. Windows 宿主机访问测试仍需补充；
8. Redis、监控告警、ELK、高可用和 Kubernetes 均尚未实施。
