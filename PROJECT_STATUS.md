# Ops Platform 项目状态

> 最后更新：2026-07-24
> 当前阶段：阶段 3——工单管理系统与 MySQL 数据持久化
> 本地开发版本：`ops-platform-api v0.2.0`（内存版工单 API 检查点）
> 远端部署基线：`ops-platform-api v0.1.0`
> 总体状态：阶段 2 已完成，阶段 3 进行中，完整 `v0.2.0` 尚未完成

## 1. 项目目标

本项目用于搭建一套面向运维/SRE 校招、实习和个人能力展示的综合实践平台。

项目以轻量级运维工单管理系统作为业务主体，通过真实业务接口、数据存储、服务监控、日志采集、故障告警和高可用场景，逐步集成以下能力：

* Ansible 自动化配置与部署；
* Docker 应用容器化；
* MySQL 工单数据持久化；
* Redis 缓存、临时数据和限流支持；
* Prometheus、Grafana 和 Alertmanager 监控告警；
* Filebeat、Logstash、Elasticsearch 和 Kibana 日志采集与分析；
* Nginx 反向代理、负载均衡和 Keepalived 高可用；
* 故障演练、Runbook 和 Postmortem；
* 后续扩展 Kubernetes 多副本、自愈和滚动更新能力。

最终日志方案确定为：

```text
Filebeat
  → Logstash
  → Elasticsearch
  → Kibana
```

项目最终使用 ELK，不使用 Loki 替代最终日志系统。

## 2. 当前总体架构

```text
Windows 11
└── WSL2 Ubuntu 24.04
    ├── 项目源码与 Git 仓库：~/ops-platform
    ├── 本地开发代码：ops-platform-api v0.2.0
    ├── Python 自动化测试
    ├── Ansible 控制节点
    └── SSH 管理 VMware 虚拟机

VMware 虚拟机
├── app-server（192.168.210.10）
│   ├── Docker Engine
│   ├── Docker Compose
│   └── ops-platform-api:0.1.0
│
└── ops-server（192.168.210.20）
    ├── MySQL（待部署）
    ├── Redis（待部署）
    ├── Prometheus / Grafana / Alertmanager（待部署）
    └── Elasticsearch / Logstash / Kibana（待部署）
```

当前职责划分：

* WSL Ubuntu 负责源码维护、Git 管理、本地测试和 Ansible 控制；
* app-server 负责运行 Flask、Gunicorn 和 API 容器；
* ops-server 已纳入 Ansible 管理，后续负责数据库、缓存、监控和日志服务；
* 当前远端运行版本仍为 `v0.1.0`；
* 本地已经完成 `v0.2.0` 内存版工单 API，但尚未部署到 app-server；
* 后续增加应用节点后，再引入 Nginx、Keepalived 和多实例高可用架构。

## 3. 阶段进度总览

| 阶段   | 主要内容                                        | 当前状态 | 完成度   |
| ---- | ------------------------------------------- | ---- | ----- |
| 阶段 1 | WSL、VMware、SSH、Ansible 控制基础                 | 已完成  | 100%  |
| 阶段 2 | Flask 应用、Docker 镜像、Compose 与远端容器化运行         | 已完成  | 100%  |
| 阶段 3 | 工单管理系统与 MySQL 数据持久化                         | 进行中  | 约 30% |
| 阶段 4 | Redis 缓存与应用能力增强                             | 未开始  | 0%    |
| 阶段 5 | Prometheus、Grafana、Alertmanager 监控告警        | 未开始  | 0%    |
| 阶段 6 | Filebeat、Logstash、Elasticsearch、Kibana 日志系统 | 未开始  | 0%    |
| 阶段 7 | Nginx、应用多实例和 Keepalived 高可用                 | 未开始  | 0%    |
| 阶段 8 | 故障演练、Runbook、Postmortem 和项目验收               | 未开始  | 0%    |
| 扩展阶段 | Kubernetes 部署、自愈和滚动更新                       | 规划中  | 0%    |

> 完成度用于表示当前实施进度，不代表各阶段工作量完全相同。

阶段 3 当前约完成 30%，主要依据：

* 工单业务分层结构已经建立；
* 内存版工单核心接口已经实现；
* 15 项自动化测试已经通过；
* MySQL 部署、数据表、数据库 Repository、数据库集成测试和远端 `v0.2.0` 部署尚未完成。

## 4. 已完成内容

### 4.1 基础环境

* Windows 11 已启用 WSL2；
* WSL Ubuntu 24.04 已完成安装和基础配置；
* VMware 中已准备 app-server 和 ops-server；
* WSL 已能通过 SSH 免密管理两台服务器；
* app-server 地址为 `192.168.210.10`；
* ops-server 地址为 `192.168.210.20`；
* app-server 根分区已完成 LVM 扩容；
* 项目 Git 仓库位于 `~/ops-platform`。

### 4.2 Ansible 自动化基础

* 已建立 Ansible Inventory、主机组和变量目录；
* app-server 和 ops-server 已纳入 Ansible 管理；
* 已完成服务器基础连通性和信息检查；
* 已完成 Ansible Playbook 语法检查；
* 已完成 app-server Docker Engine 自动化安装 Role；
* 已安装 Docker Engine、Docker CLI、containerd、Buildx 和 Docker Compose Plugin；
* Docker 安装 Playbook 已完成重复执行验证；
* 已理解并验证 Playbook、Role、Inventory、变量、条件判断和幂等性等核心概念。

### 4.3 Flask 应用与基础接口

已创建 `ops-platform-api` Flask 应用，并使用 Gunicorn 作为 WSGI 服务。

以下基础运维接口已经实现并通过验证：

| 接口             | 作用        | 当前状态          |
| -------------- | --------- | ------------- |
| `/`            | 返回应用基础信息  | 已验证           |
| `/healthz`     | 应用存活检查    | 已验证           |
| `/readyz`      | 应用就绪检查    | 已验证，暂未包含数据库检查 |
| `/api/version` | 返回应用名称和版本 | 已验证           |

其他已完成内容：

* Flask 配置已拆分；
* 应用名称和版本支持通过环境变量注入；
* Gunicorn 已作为容器启动进程；
* 已加入 `PyMySQL==1.1.1`，为连接 MySQL 做准备；
* Python 源码语法检查已通过；
* 基础接口在 app-server 本机和 WSL 跨主机访问均已通过。

### 4.4 Docker 与 Compose 容器化

* 使用 `python:3.12.13-slim-bookworm` 作为基础镜像；
* Dockerfile 已配置非 root 用户 `appuser`；
* Dockerfile 已配置 `/healthz` 健康检查；
* 已完成 `.dockerignore`；
* 已完成 API-only 的 `compose.yaml`；
* 已成功构建镜像 `ops-platform-api:0.1.0`；
* 已通过 Docker Compose 创建和运行 API 容器；
* 宿主机端口 `5000` 已映射到容器端口 `5000`；
* 容器最后验收状态为 `Up (healthy)`；
* WSL 到 app-server 的跨主机访问链路已经打通；
* 阶段 2 的容器化部署、验收和复盘已经完成。

### 4.5 内存版工单业务模块

本地 `v0.2.0` 已经建立工单业务分层，当前包括：

```text
HTTP API
  → TicketService
  → TicketRepository
  → 内存数据存储
```

各层职责如下：

| 层级                | 当前职责            | 当前状态      |
| ----------------- | --------------- | --------- |
| Ticket Model      | 表示工单业务对象及字段     | 已完成       |
| Ticket Repository | 封装工单数据访问操作      | 已完成内存版本   |
| TicketService     | 处理创建、查询和状态流转规则  | 已完成当前核心能力 |
| Flask API         | 接收请求并返回 HTTP 响应 | 已完成四类核心接口 |
| MySQL Repository  | 使用数据库保存工单       | 尚未实现      |

当前分层的意义：

* Flask 路由不直接管理工单数据；
* Service 层集中处理业务规则；
* Repository 层隔离数据存储方式；
* 后续可以用 MySQL Repository 替换内存 Repository；
* 上层 API 和核心业务规则不需要因为存储方式变化而整体重写。

### 4.6 已完成的工单接口

| 方法       | 接口                         | 作用     | 当前状态 |
| -------- | -------------------------- | ------ | ---- |
| `POST`   | `/api/tickets`             | 创建工单   | 已完成  |
| `GET`    | `/api/tickets`             | 查询工单列表 | 已完成  |
| `GET`    | `/api/tickets/<id>`        | 查询单个工单 | 已完成  |
| `PATCH`  | `/api/tickets/<id>/status` | 修改工单状态 | 已完成  |
| `PUT`    | `/api/tickets/<id>`        | 完整修改工单 | 尚未实现 |
| `DELETE` | `/api/tickets/<id>`        | 删除工单   | 尚未实现 |

当前接口已经包含：

* 请求数据读取；
* 必填字段校验；
* 字段值和状态值校验；
* 工单不存在处理；
* 工单状态流转约束；
* 成功响应和错误响应；
* 与处理结果相匹配的 HTTP 状态码。

### 4.7 当前工单状态流转

当前状态设计为：

```text
open
  → in_progress
  → resolved
  → closed
```

中文含义：

| 状态            | 含义  |
| ------------- | --- |
| `open`        | 待处理 |
| `in_progress` | 处理中 |
| `resolved`    | 已解决 |
| `closed`      | 已关闭 |

当前实现通过 Service 层控制状态变更，避免由 API 路由直接随意修改状态。

关闭后的工单原则上不再直接修改；是否增加重新打开能力，将根据后续业务需求决定。

### 4.8 自动化测试

内存版工单 API 已完成自动化测试。

当前测试结果：

```text
15 passed
```

测试范围包括：

* 工单创建；
* 工单列表查询；
* 单条工单查询；
* 工单不存在处理；
* 请求参数校验；
* 状态字段校验；
* 工单状态更新；
* 非法状态流转处理；
* HTTP 响应和状态码；
* 基础接口回归检查。

当前代码审查和 15 项测试已经完成，本次检查点提交后不重复执行同一组测试，除非后续代码发生变化或发现新的问题。

## 5. 当前版本与部署基线

### 5.1 本地开发版本

| 项目       | 当前值                       |
| -------- | ------------------------- |
| 开发环境     | WSL Ubuntu                |
| 仓库目录     | `~/ops-platform`          |
| 本地开发版本   | `ops-platform-api v0.2.0` |
| 数据存储方式   | 进程内存                      |
| 工单核心接口   | 四类接口已完成                   |
| 自动化测试    | 15 项通过                    |
| MySQL 连接 | 尚未完成                      |
| 远端部署     | 尚未完成                      |

### 5.2 远端部署版本

| 项目       | 当前值                      |
| -------- | ------------------------ |
| 目标服务器    | `app-server`             |
| 服务器地址    | `192.168.210.10`         |
| 远端镜像     | `ops-platform-api:0.1.0` |
| 容器名称     | `ops-platform-api`       |
| 容器编排     | Docker Compose           |
| 端口映射     | `5000:5000`              |
| Web 框架   | Flask 3.1.3              |
| WSGI 服务  | Gunicorn 26.0.0          |
| 容器最后验收状态 | `Up (healthy)`           |
| 版本定位     | 阶段 2 容器化部署验证版            |

当前已经验收的远端访问链路：

```text
WSL Ubuntu
  → VMware 虚拟网络
  → app-server:5000
  → Docker 端口映射
  → Gunicorn
  → Flask
```

必须明确区分：

```text
WSL 本地代码：v0.2.0 内存版工单 API
app-server 服务：v0.1.0 容器化验证版
完整 v0.2.0：尚未完成
```

因此，当前不能把 app-server 写成已经部署 `v0.2.0`。

## 6. 当前验收结果

| 验收项                           | 结果  | 说明                        |
| ----------------------------- | --- | ------------------------- |
| WSL、VMware 和 SSH 管理链路         | 通过  | 两台服务器已纳入管理                |
| Ansible 基础配置                  | 通过  | Inventory、变量和 Playbook 可用 |
| Docker Engine 自动化安装           | 通过  | 已在 app-server 验证          |
| Docker Compose                | 通过  | 正式配置当前只编排 API             |
| `ops-platform-api:0.1.0` 镜像构建 | 通过  | 阶段 2 基线                   |
| 远端 API 容器启动                   | 通过  | 最后状态为 `healthy`           |
| app-server 本机访问               | 通过  | 基础接口可访问                   |
| WSL 跨主机访问                     | 通过  | 四个基础接口返回 HTTP 200         |
| Windows CMD 访问                | 待验证 | 尚未保留最终验收记录                |
| 工单 Model                      | 通过  | 本地代码已实现                   |
| 内存 Repository                 | 通过  | 当前仅保存进程内数据                |
| TicketService                 | 通过  | 核心业务规则已实现                 |
| 四类工单接口                        | 通过  | 创建、列表、详情、状态更新             |
| 自动化测试                         | 通过  | 15 项测试通过                  |
| `PUT` 完整修改接口                  | 未完成 | 后续根据版本范围实现                |
| `DELETE` 删除接口                 | 未完成 | 后续根据版本范围实现                |
| MySQL 服务部署                    | 未完成 | ops-server 尚未部署正式 MySQL   |
| MySQL Repository              | 未完成 | 当前仍使用内存 Repository        |
| 数据持久化                         | 未完成 | 应用重启后数据会丢失                |
| 数据库版 `/readyz`                | 未完成 | 当前未检查数据库连通性               |
| 远端 `v0.2.0` 部署                | 未完成 | app-server 仍运行 `v0.1.0`   |

## 7. 当前版本定位

### 7.1 `v0.1.0`

`ops-platform-api v0.1.0` 是阶段 2 的容器化部署验证版，用于验证：

```text
源码
  → Docker 镜像构建
  → Docker Compose 编排
  → Gunicorn 启动
  → Flask 提供服务
  → Docker 健康检查
  → WSL 跨主机访问
```

该版本不是完整工单业务系统。

### 7.2 当前内存版 `v0.2.0`

当前本地 `v0.2.0` 检查点用于验证：

```text
Flask API
  → Service 业务逻辑
  → Repository 数据访问抽象
  → 内存数据存储
  → 自动化测试
```

该检查点已经证明工单业务分层、核心接口和状态流转逻辑可以工作，但不具备正式持久化能力。

### 7.3 完整 `v0.2.0`

完整 `v0.2.0` 至少需要完成：

* ops-server 正式部署 MySQL；
* 创建项目数据库和最小权限业务用户；
* 创建工单数据表；
* 实现 MySQL Repository；
* 将应用配置切换为数据库连接配置；
* 增加数据库初始化或迁移机制；
* 扩展 `/readyz` 数据库连通性检查；
* 增加数据库集成测试；
* 构建新的 API 镜像；
* 部署到 app-server；
* 验证容器重启后数据不丢失；
* 验证 Gunicorn 多 Worker 共享同一份数据；
* 完成完整阶段验收和复盘。

只有这些内容经过实际执行和验收后，才能将完整 `v0.2.0` 标记为完成。

## 8. 当前限制、风险与注意事项

| 风险或限制                       | 可能影响             | 后续处理                                |
| --------------------------- | ---------------- | ----------------------------------- |
| 工单数据保存在进程内存中                | 应用重启后数据全部丢失      | 使用 MySQL Repository 替换内存 Repository |
| Gunicorn 多 Worker 内存不共享     | 不同请求可能读取到不同工单数据  | 所有 Worker 统一连接 MySQL                |
| 本地代码为 `v0.2.0`，远端为 `v0.1.0` | 容易混淆开发状态与部署状态    | 文档中持续区分本地版本和远端基线                    |
| MySQL 尚未正式部署                | 无法完成持久化和数据库集成测试  | 下一步在 ops-server 部署 MySQL            |
| `/readyz` 尚未检查数据库           | 数据库故障时应用仍可能返回就绪  | 数据库接入后增加连通性检查                       |
| `PUT` 和 `DELETE` 尚未实现       | 当前不属于完整 CRUD     | 在完整 `v0.2.0` 范围内继续评估和实现             |
| Windows CMD 验收记录缺失          | 宿主机访问链路未完全闭环     | 后续补充 Windows 侧访问验证                  |
| 旧 MySQL 容器不属于正式架构           | 容易与后续正式 MySQL 混淆 | 不将旧容器计入正式成果，保留旧数据卷                  |
| 当前只有一个应用实例                  | 不具备应用层高可用能力      | 后续增加应用实例、Nginx 和 Keepalived         |
| Redis、监控和 ELK 尚未实施          | 项目暂不具备完整 SRE 能力  | 按后续阶段逐步实施                           |
| 文档可能与实际状态脱节                 | 容易提前记录未完成成果      | 每个里程碑后依据真实验收结果更新                    |

## 9. 下一步与后续实施路线

### 9.1 当前唯一下一步

本次内存版工单 API 检查点提交完成后，唯一的下一实施步骤是：

```text
在 ops-server 部署 MySQL，并完成基础运行验收
```

该步骤只负责确认 MySQL 服务能够在 ops-server 正常启动和运行，不会一次完成整个数据库接入。

开始实施时，需要先确认：

* ops-server 当前可以启动；
* Windows 宿主机能够访问 `192.168.210.20`；
* WSL 可以通过 SSH 或 Ansible 管理 ops-server；
* ops-server 的磁盘、内存和 Docker 环境满足部署要求。

### 9.2 阶段 3 后续顺序

1. 确认 ops-server 网络和 Ansible 管理状态；
2. 在 ops-server 部署 MySQL；
3. 验证 MySQL 容器或服务健康状态；
4. 创建项目数据库；
5. 创建最小权限业务用户；
6. 验证 app-server 到 MySQL 的网络连接；
7. 定稿工单数据表结构；
8. 建立数据库初始化或迁移机制；
9. 实现 MySQL Repository；
10. 通过配置选择数据存储实现；
11. 扩展 `/readyz` 数据库连通性检查；
12. 增加数据库集成测试；
13. 根据版本范围完成 `PUT` 和 `DELETE` 接口；
14. 构建 `ops-platform-api:0.2.0` 镜像；
15. 部署远端 `v0.2.0`；
16. 验证工单数据持久化；
17. 验证容器重启后数据不丢失；
18. 验证 Gunicorn 多 Worker 共享数据；
19. 完成阶段 3 验收；
20. 完成阶段 3 复盘和 Git 检查点提交。

### 9.3 后续大阶段安排

#### 阶段 4：Redis

* 在 ops-server 部署 Redis；
* 设计适合本项目的缓存场景；
* 增加缓存失效和降级处理；
* 验证 Redis 故障不会破坏核心工单数据；
* 根据实际业务需要增加临时数据、限流或分布式锁能力。

#### 阶段 5：监控与告警

* 部署 Prometheus；
* 部署 Node Exporter；
* 部署 cAdvisor；
* 部署 Grafana；
* 部署 Alertmanager；
* 暴露 Flask 应用指标；
* 监控服务器、容器、API 和数据库；
* 配置告警规则和告警通知；
* 建立监控仪表盘。

#### 阶段 6：ELK 日志系统

* 部署 Elasticsearch；
* 部署 Logstash；
* 部署 Kibana；
* 部署 Filebeat；
* 收集 API 容器日志；
* 收集 Nginx、MySQL 和系统日志；
* 解析访问日志、错误日志和工单操作日志；
* 建立 Kibana 查询和可视化；
* 验证日志检索和故障定位流程。

最终链路必须为：

```text
应用和服务器日志
  → Filebeat
  → Logstash
  → Elasticsearch
  → Kibana
```

#### 阶段 7：高可用

* 增加应用服务实例；
* 部署 Nginx 反向代理和负载均衡；
* 配置 upstream 健康检查；
* 部署 Keepalived；
* 配置虚拟 IP；
* 验证单个应用实例故障；
* 验证 Nginx 节点故障切换；
* 验证用户访问不中断或能够快速恢复。

#### 阶段 8：故障演练与项目验收

* 模拟 API 容器退出；
* 模拟 MySQL 不可用；
* 模拟 Redis 不可用；
* 模拟磁盘空间不足；
* 模拟 CPU、内存和连接数异常；
* 验证 Prometheus 告警；
* 验证 ELK 日志定位；
* 编写 Runbook；
* 编写 Postmortem；
* 整理最终架构图、部署文档和项目展示材料；
* 完成项目整体复盘和验收。

#### 扩展阶段：Kubernetes

* 编写 Kubernetes Deployment；
* 编写 Service 和 Ingress；
* 配置 ConfigMap 和 Secret；
* 配置 liveness 和 readiness 探针；
* 配置多副本；
* 验证 Pod 自愈；
* 验证滚动更新和回滚；
* 将监控和日志能力迁移或接入 Kubernetes 环境。

## 10. 项目文档维护要求

当前项目长期维护文档位于仓库根目录：

| 文档                          | 用途                | 更新时机       |
| --------------------------- | ----------------- | ---------- |
| `PROJECT_STATUS.md`         | 总体阶段、当前基线、风险和后续路线 | 每个里程碑后     |
| `DAILY_LOG.md`              | 当日操作、问题、命令、结果和下一步 | 每次实施结束后    |
| `ARCHITECTURE_DECISIONS.md` | 架构决策、原因、取舍和影响     | 架构发生变化时    |
| `README.md`                 | 项目介绍、启动方式和展示入口    | 使用方式变化时    |
| `sre/runbooks/`             | 故障处理手册            | 新增服务或完成演练后 |
| `sre/postmortems/`          | 故障复盘记录            | 每次正式故障演练后  |

维护原则：

* 只有实际执行并验收通过的内容才能标记为“已完成”；
* 已完成代码但尚未运行验证的内容标记为“待验证”；
* 计划中的 MySQL、Redis、监控、ELK、高可用和 Kubernetes 不得提前计入成果；
* 本地开发版本与远端部署版本必须分开记录；
* 镜像、容器、端口、服务器或架构变化后更新部署基线；
* `PROJECT_STATUS.md` 记录总体状态；
* `DAILY_LOG.md` 记录实际操作过程；
* `ARCHITECTURE_DECISIONS.md` 记录为什么采用当前方案；
* 三份文档不能相互替代；
* Git 暂存时只选择确认过的正式文件，不使用 `git add .`；
* `*.bak` 等临时备份文件不得加入正式提交。

## 11. 最近一次状态结论

截至 2026-07-24：

1. 阶段 1 的基础环境、SSH 免密和 Ansible 纳管已经完成；
2. 阶段 2 的 Flask、Gunicorn、Docker 和 Compose 容器化链路已经完成；
3. app-server 当前远端部署基线仍为 `ops-platform-api:0.1.0`；
4. 远端容器最后验收状态为 `Up (healthy)`；
5. app-server 本机和 WSL 跨主机访问已经通过；
6. WSL 本地已经进入 `ops-platform-api v0.2.0` 开发；
7. Ticket Model、内存 Repository 和 TicketService 已经完成；
8. 创建、列表、详情和状态更新四类工单接口已经完成；
9. 内存版工单 API 的 15 项自动化测试已经通过；
10. `PUT` 完整修改和 `DELETE` 删除接口尚未完成；
11. 当前工单数据只保存在进程内存中；
12. MySQL 尚未正式部署，MySQL Repository 尚未实现；
13. `/readyz` 尚未包含数据库连通性检查；
14. 本地 `v0.2.0` 尚未部署到 app-server；
15. 当前不能把完整 `v0.2.0` 标记为完成；
16. 本次检查点结束后的唯一下一步是在 ops-server 部署 MySQL并完成基础运行验收；
17. Redis、监控告警、ELK、高可用、故障演练和 Kubernetes 均按照后续阶段继续实施。
