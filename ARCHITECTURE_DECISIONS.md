# 架构决策记录

## ADR-001：使用 WSL 作为 Ansible 控制节点

### 决策

使用 WSL Ubuntu 24.04 作为 Ansible 控制节点，而不是额外创建一台 VMware 虚拟机作为控制节点。

### 原因

- WSL 更轻量，占用资源更少；
- 便于使用 Windows Terminal 和 VS Code；
- 当前电脑内存为 16 GB，需要为 app-server、ops-server、后续 ELK 和 Kubernetes 留资源；
- Ansible 控制节点主要负责 SSH、Playbook、Git 和自动化命令，不需要完整虚拟硬件。

### 影响

- 控制节点与被管理节点分离；
- 能练习真实 SSH 和 Ansible 远程管理；
- 后续 Git、Terraform、kubectl、helm 等工具都可以放在 WSL 中。

---

## ADR-002：使用 VMware VMnet8 NAT 网络

### 决策

app-server 和 ops-server 使用 VMware VMnet8 NAT 网络。

### 当前网络

    子网：192.168.210.0/24
    网关：192.168.210.2
    DNS：192.168.210.2

### 原因

- NAT 模式比桥接模式更稳定；
- 不依赖外部 Wi-Fi 或校园网分配地址；
- 本地实验更容易固定 IP；
- 两台虚拟机可通过 NAT 访问外网。

---

## ADR-003：为服务器配置静态 IP

### 决策

为两台 VMware Ubuntu Server 配置静态 IP：

    app-server：192.168.210.10
    ops-server：192.168.210.20

### 原因

- DHCP 地址可能变化；
- Ansible Inventory 需要稳定地址；
- 后续 Nginx、MySQL、Redis、Prometheus 配置需要固定目标；
- 便于故障排查和文档记录。

---

## ADR-004：从 app-server 完整克隆 ops-server

### 决策

从 app-server 基础快照完整克隆创建 ops-server。

### 原因

- 节省重复安装 Ubuntu 和基础软件的时间；
- 保留 SSH、sudo、基础目录、基础工具等配置；
- 完整克隆拥有独立虚拟磁盘，适合长期项目使用。

### 风险

完整克隆会复制：

- 主机名；
- IP；
- machine-id；
- SSH 主机密钥。

### 处理

ops-server 克隆后已完成：

- 主机名改为 ops-server；
- IP 改为 192.168.210.20；
- machine-id 重新生成；
- SSH 主机密钥重新生成。

---

## ADR-005：变量目录放在 ansible/inventory 下

### 决策

使用以下结构保存变量：

    ansible/inventory/group_vars/
    ansible/inventory/host_vars/

### 原因

Inventory 文件位于：

    ansible/inventory/hosts.ini

将变量放在 Inventory 目录旁边，Ansible 能稳定加载。

---

## ADR-006：使用 managed 父组管理真实服务器

### 决策

创建：

    [managed:children]
    app
    ops

### 原因

all 组包含 WSL 本机 localhost，而很多服务器配置操作不应该应用到控制节点。

### 影响

后续服务器级操作统一使用：

    ansible managed ...

而不是：

    ansible all ...
---

## ADR-007：采用 WSL、app-server、ops-server 三层职责划分

**状态：部分实施**

### 决策

三类节点按以下职责划分：

| 节点 | 地址 | 主要职责 |
| --- | --- | --- |
| WSL Ubuntu | 动态地址 | 代码与 Git 管理、Ansible 控制、自动化命令、后续 Terraform、kubectl 和 Helm 客户端 |
| app-server | `192.168.210.10` | 运行工单 API、Gunicorn、Docker 容器及后续应用侧代理和采集组件 |
| ops-server | `192.168.210.20` | 运行 MySQL、Redis、Prometheus、Grafana、Alertmanager 和 ELK 等支撑服务 |

### 原因

- 将控制平面、业务工作负载和支撑服务分离，职责更清晰；
- 可以练习跨主机访问、服务发现、监控采集和集中日志；
- 在只有 16 GB 内存的实验环境中，先使用两台虚拟机控制资源占用；
- 便于后续根据资源情况扩展第二个应用节点或 Kubernetes 节点。

### 当前边界

- app-server 上的 Docker Engine 和 `ops-platform-api:0.1.0` 已经部署并验证；
- ops-server 已完成基础纳管，但 MySQL、Redis、监控和 ELK 尚未部署；
- 当前架构不是高可用架构，不能把单台 app-server 描述为已经具备故障切换能力。

---

## ADR-008：应用使用 Docker、Gunicorn 和非 root 用户运行

**状态：已实施**

### 决策

Flask 应用以 Docker 镜像交付，并在容器内通过 Gunicorn 运行；容器运行阶段使用普通用户 `appuser`，不直接使用 Flask 开发服务器，也不以 root 用户运行应用进程。

当前运行基线：

```text
镜像：ops-platform-api:0.1.0
容器：ops-platform-api
宿主机端口：5000
容器端口：5000
监听地址：0.0.0.0:5000
Gunicorn 导入路径：ops_app.app:app
```

### 原因

- Docker 统一运行环境和依赖版本；
- Gunicorn 比 Flask 自带开发服务器更适合部署场景；
- 非 root 用户可以降低容器进程被利用后的权限风险；
- 镜像版本标签便于发布、回滚和问题追踪。

### 影响

- 应用配置通过环境变量注入，不把环境相关配置写死在镜像中；
- 应用日志优先输出到标准输出和标准错误，便于 Docker 与 Filebeat 采集；
- 每次正式修改应用代码后都应生成新的镜像版本，不能长期覆盖同一个版本标签；
- 后续由 Ansible 或 CI/CD 自动完成构建、发布和容器更新。

---

## ADR-009：将 v0.1.0 定义为部署验证版，v0.2.0 开发工单系统

**状态：已决定，v0.1.0 已实施，v0.2.0 尚未实施**

### 决策

`v0.1.0` 只用于验证以下部署链路：

```text
源码 → Docker 镜像 → Gunicorn → Flask → 健康检查 → 跨主机访问
```

最终业务主体从 `v0.2.0` 开始升级为轻量级运维工单管理系统，不把当前几个基础接口当作最终后端成果。

### v0.2.0 核心业务范围

- 创建、查看、修改和删除工单；
- 工单状态流转：待处理、处理中、已解决、已关闭；
- 工单优先级：P1、P2、P3、P4；
- 工单指派与处理人记录；
- 工单创建时间、更新时间和处理记录；
- 使用 MySQL 持久化工单数据；
- 为后续监控指标、日志检索和告警规则提供真实业务对象。

### 首批 API 规划

```text
POST   /api/tickets
GET    /api/tickets
GET    /api/tickets/<id>
PUT    /api/tickets/<id>
DELETE /api/tickets/<id>
PATCH  /api/tickets/<id>/status
```

### 原因

- 只有健康检查接口不足以体现 MySQL、Redis、监控、日志和告警的实际价值；
- 工单系统与运维场景直接相关，便于设计 P1 超时、错误率升高和服务不可用等告警；
- 业务复杂度适中，适合当前学习阶段，也能形成较完整的秋招项目叙事。

### 范围控制

第一阶段不追求复杂前端、微服务拆分和大型权限系统。先完成清晰的数据模型、REST API、数据库持久化、测试和可观测性，再逐步扩展。

---

## ADR-010：保留标准化的健康、就绪和版本接口

**状态：部分实施**

### 决策

工单系统扩展后继续保留以下基础接口：

| 接口 | 作用 | 当前状态 |
| --- | --- | --- |
| `/healthz` | 判断应用进程是否存活 | 已实施 |
| `/readyz` | 判断应用是否可以接收请求 | 已实施基础版 |
| `/api/version` | 返回服务名称和版本 | 已实施 |

### 原因

- Docker `HEALTHCHECK` 可以调用 `/healthz`；
- Nginx 或负载均衡器可以根据健康状态摘除异常实例；
- Prometheus Blackbox Exporter 可对接口进行外部探测；
- Kubernetes 后续可分别配置 liveness probe 和 readiness probe；
- 版本接口便于确认部署结果和回滚状态。

### 后续要求

- `/healthz` 只反映进程存活，不执行耗时的外部依赖检查；
- 接入 MySQL 后，`/readyz` 应检查数据库连接等关键依赖；
- 依赖异常时，`/readyz` 应返回非 200 状态，避免继续接收业务请求；
- 健康接口不得泄露数据库密码、内部堆栈和其他敏感信息。

---

## ADR-011：MySQL 作为工单主数据存储，部署在 ops-server

**状态：已决定，尚未实施**

### 决策

工单、用户、指派关系和操作记录等需要持久保存的数据使用 MySQL；MySQL 首阶段部署在 ops-server，由 app-server 上的 API 容器通过 VMnet8 网络访问。

### 原因

- 工单数据具有明确的关系结构和事务需求；
- MySQL 能体现数据库部署、用户授权、备份恢复、连接监控和故障排查能力；
- 数据库与应用容器分离，可以练习真实的跨主机依赖关系；
- 避免因重新创建应用容器而丢失业务数据。

### 约束

- 数据库只监听项目需要的网络接口，不直接暴露给无关网络；
- 为应用创建最小权限数据库账户，不使用 MySQL root 账户连接应用；
- 数据库密码不得写入 Git 仓库或 Dockerfile；
- 使用 Docker Volume 或明确的宿主机数据目录持久化数据；
- 部署完成后必须补充备份与恢复演练。

---

## ADR-012：Redis 只承担缓存和临时状态，不作为工单主数据库

**状态：已决定，尚未实施**

### 决策

Redis 用于工单统计缓存、热点数据、临时状态或后续限流功能；工单主数据仍以 MySQL 为准。

### 原因

- 避免把需要可靠持久化和关系查询的工单数据错误地放入缓存系统；
- 可以通过缓存命中率、缓存失效和 Redis 故障降级体现真实运维场景；
- Redis 异常时，核心工单查询应尽量回退到 MySQL，而不是直接丢失数据。

### 实施顺序

先完成 MySQL 持久化和正确性验证，再接入 Redis。不能为了展示技术栈而在没有明确用途时提前增加缓存复杂度。

---

## ADR-013：最终日志平台使用 ELK，不使用 Loki 替代

**状态：已决定，尚未实施**

### 决策

项目最终日志链路采用：

```text
应用与容器日志
  → Filebeat
  → Logstash
  → Elasticsearch
  → Kibana
```

不使用 Loki 作为最终日志系统。

### 原因

- ELK 能完整练习日志采集、解析、字段规范、索引管理、检索和可视化；
- Logstash 适合处理访问日志、错误日志和工单操作审计日志；
- Elasticsearch 与 Kibana 是运维岗位常见的日志平台技术；
- 工单系统能够产生具有业务意义的结构化日志，便于展示端到端排障过程。

### 约束

- 应用日志应尽量结构化，并包含请求 ID、接口、状态码、耗时和工单 ID 等字段；
- 密码、令牌和个人敏感信息不得写入日志；
- ELK 对内存要求较高，应在资源评估后分阶段启动；
- 必须设置索引生命周期或清理策略，避免实验环境磁盘持续增长。

---

## ADR-014：监控与日志采用分阶段部署，不在 16 GB 环境中长期全量同时运行

**状态：已决定，尚未实施**

### 决策

在当前 16 GB 物理内存限制下，按阶段部署和验收 MySQL、Redis、Prometheus、Grafana、Alertmanager 与 ELK。需要测试某一阶段时再启动相应组件，不默认让所有重型服务长期同时运行。

### 原因

- Elasticsearch、Logstash、Kibana 和 Kubernetes 同时运行会显著占用内存；
- 资源不足会导致 OOM、虚拟机卡顿和服务假故障，影响学习与验收；
- 分阶段实施仍然可以保留完整架构和操作记录。

### 影响

- 每个阶段需要记录虚拟机内存、磁盘和关键进程资源使用情况；
- Docker Compose 应支持按服务或 profile 启动；
- Kubernetes 阶段开始前，需要重新评估 VMware 虚拟机数量与资源分配；
- 项目文档应区分“架构已规划”和“服务当前正在运行”。

---

## ADR-015：WSL Git 仓库是源码唯一可信来源

**状态：部分实施**

### 决策

WSL 中的 `~/ops-platform` Git 仓库作为代码、Ansible、Compose 文件和项目文档的唯一可信来源。app-server 上的 `/home/opsadmin/ops-platform-build` 只是构建工作目录，不作为长期维护源码的主位置。

### 原因

- 避免 WSL 和服务器上出现两套内容不一致的源码；
- Git 可以记录修改历史、版本和回滚点；
- 服务器应主要承担构建与运行职责，不直接进行无法追踪的源码修改；
- 便于后续用 Ansible 或 CI/CD 取代手工 `scp`。

### 约束

- 正式修改先在 WSL 仓库完成并检查；
- 同步到服务器前明确排除 `.venv`、缓存、密钥和其他无关文件；
- app-server 上的临时修改必须回写到 Git 仓库，否则不得视为正式版本；
- 后续建立自动化发布流程后，逐步停止手工复制源码。

---

## ADR-016：高可用采用演进式方案，当前不宣称已实现 HA

**状态：已决定，尚未实施**

### 决策

高可用能力分阶段实现：

1. 先完成单实例应用、数据库、监控、日志和自动化部署；
2. 再增加至少第二个应用实例，并通过 Nginx 进行负载均衡；
3. 具备两个负载均衡节点后，再使用 Keepalived 提供虚拟 IP 和入口故障切换；
4. 后期引入 Kubernetes，练习副本、自愈、滚动更新和服务发现。

### 原因

- Keepalived 需要至少两个可参与主备切换的节点，当前单台 app-server 无法形成完整入口高可用；
- 单纯安装 Nginx 或 Keepalived 不等于系统已经具备端到端高可用；
- 先完成可观测、可部署的单实例基线，更容易定位后续多节点问题；
- 演进式实现能清楚展示从单机容器到高可用、再到 Kubernetes 的架构成长过程。

### 验收原则

只有完成实际故障注入和切换验证后，才能把对应层级标记为“高可用已完成”。至少需要验证：

- 停止一个应用实例后，业务仍可访问；
- 停止主负载均衡节点后，虚拟 IP 能切换；
- 告警能够发现故障；
- 日志和监控能够支持故障定位；
- 恢复节点后，服务能按预期重新加入。

---

## 当前架构基线（2026-07-21）

```text
Windows 11
  ├─ Windows CMD / 浏览器
  └─ WSL Ubuntu 24.04
       ├─ Git 仓库：~/ops-platform
       ├─ Ansible 控制节点
       └─ SSH / 自动化命令
              │
              └── VMware VMnet8 NAT：192.168.210.0/24
                    ├─ app-server：192.168.210.10
                    │    └─ Docker
                    │         └─ ops-platform-api:0.1.0
                    │              └─ Gunicorn + Flask :5000
                    │
                    └─ ops-server：192.168.210.20
                         └─ 已纳管，支撑服务尚未部署
```

### 已完成的架构验收

- WSL 能通过 SSH 和 Ansible 管理 app-server、ops-server；
- app-server 已通过 Ansible 安装 Docker Engine；
- `ops-platform-api:0.1.0` 镜像构建成功；
- 容器以 Gunicorn 和普通用户运行；
- Docker 健康状态为 `healthy`；
- WSL 能访问 app-server 的 `/`、`/healthz`、`/readyz` 和 `/api/version`；
- 当前版本已经完成容器化部署链路验证。

### 尚未完成的架构能力

- Windows CMD 到应用服务的最终访问验证；
- 工单业务接口与数据模型；
- MySQL 数据持久化；
- Redis 缓存；
- Prometheus、Grafana 和 Alertmanager；
- Filebeat、Logstash、Elasticsearch 和 Kibana；
- Nginx 负载均衡与 Keepalived 故障切换；
- Kubernetes 部署、自愈与滚动更新；
- CI/CD 自动发布流程。

---

## ADR 维护要求

1. 新增会长期影响目录、网络、组件、部署方式或职责边界的决定时，应增加新的 ADR；
2. 每条 ADR 至少包含决策、原因、影响或约束和当前状态；
3. 尚未实施的方案必须明确标记为“已决定，尚未实施”；
4. 如果以后改变某项决策，不直接删除旧 ADR，而是新增 ADR 并写明“替代 ADR-xxx”；
5. 每次里程碑完成后，同步维护：
   - `docs/DAILY_LOG.md`：当天做了什么；
   - `docs/PROJECT_STATUS.md`：整个项目进行到哪里；
   - `docs/ARCHITECTURE_DECISIONS.md`：为什么采用当前架构。
## ADR-017：工单模块采用 Model、Service 和 Repository 分层

**状态：部分实施；内存版本已完成，MySQL 版本尚未实施**

### 决策

工单模块采用以下调用关系：

HTTP API → TicketService → TicketRepository → 数据存储

各层职责划分如下：

- Ticket Model 表示工单业务对象及其字段；
- Flask API 层负责接收 HTTP 请求、读取请求参数并返回 HTTP 响应；
- TicketService 负责输入校验、业务规则和工单状态流转；
- TicketRepository 负责封装工单的创建、查询、更新等数据访问操作；
- 当前使用内存 TicketRepository 验证接口设计和业务规则；
- 后续实现 MySQL TicketRepository，并替换内存存储实现；
- 存储方式切换后，HTTP API 和核心业务规则不应整体重写。

### 原因

- 避免 Flask 路由同时承担请求处理、业务判断和数据存储等多种职责；
- 将状态流转等业务规则集中在 Service 层，便于测试和维护；
- 通过 Repository 隔离具体存储方式，降低从内存存储迁移到 MySQL 的改造范围；
- 在数据库尚未部署时先完成内存版本，可以优先验证接口设计、错误处理和业务流程；
- 分层后可以分别定位 API、业务规则和数据库访问问题；
- 后续增加 Redis、审计日志或其他数据能力时，不需要把所有逻辑堆积在 Flask 路由中。

### 影响与约束

- Flask 路由不得直接操作内存字典；
- Flask 路由不得直接编写 MySQL 查询和数据更新逻辑；
- TicketService 必须通过 Repository 访问工单数据；
- TicketService 不应依赖 MySQL 驱动、SQL 语句等具体实现细节；
- 内存 TicketRepository 只用于开发检查点和自动化测试，不作为正式持久化方案；
- 工单主数据仍按照 ADR-011 的决定保存到 MySQL；
- MySQL Repository 应尽量保持与内存 Repository 一致的调用接口和异常语义；
- 接入 MySQL 后，需要增加数据库集成测试和 `/readyz` 数据库连通性检查；
- 必须验证应用或容器重启后工单数据不会丢失；
- 必须验证多个 Gunicorn Worker 能够读取同一份工单数据；
- MySQL Repository 尚未完成前，不能把完整 `v0.2.0` 标记为已完成。

### 当前实施状态

截至 2026-07-24：

- Ticket Model 已实现；
- 内存 TicketRepository 已实现；
- TicketService 已实现当前核心业务规则；
- 创建工单接口已实现；
- 工单列表接口已实现；
- 工单详情接口已实现；
- 工单状态更新接口已实现；
- `PUT` 完整修改接口尚未实现；
- `DELETE` 删除接口尚未实现；
- MySQL Repository 尚未实现；
- 数据库集成测试尚未完成；
- 本地 `v0.2.0` 尚未部署到 app-server。

---

## ADR-018：工单模块采用分层自动化测试并设置里程碑验收门槛

**状态：部分实施；内存版本测试已完成，MySQL 和远端测试尚未实施**

### 决策

工单模块使用 pytest 建立自动化测试，并按照分层架构覆盖以下范围：

- Repository 层的数据创建、查询和更新行为；
- Service 层的输入校验、业务规则和状态流转；
- API 层的请求处理、响应内容和 HTTP 状态码；
- 原有健康检查、就绪检查和版本接口的回归验证；
- 后续 MySQL Repository 的数据库集成和持久化行为；
- 后续容器化部署后的远端接口与运行状态。

自动化测试结果作为开发检查点和版本里程碑的验收依据，但不同层级的测试结果不能相互替代。

### 原因

- 分层测试能够更快判断问题位于 Repository、Service 还是 API 层；
- 状态流转和参数校验属于业务规则，需要通过自动化测试防止后续修改造成回归；
- 从内存 Repository 切换到 MySQL Repository 时，原有测试可以验证接口行为是否保持一致；
- HTTP 接口能够正常返回，不代表数据已经正确持久化；
- 本地测试通过，不代表 Docker 镜像、远端网络和服务器部署已经通过；
- 将测试作为里程碑门槛，可以避免仅凭“代码已经写完”就提前宣布版本完成。

### 当前测试验收

2026-07-24 已在 WSL 本地开发环境完成内存版工单 API 自动化测试：

- pytest 共收集并执行 15 项测试；
- 最终结果为 `15 passed`；
- 已验证工单创建；
- 已验证工单列表查询；
- 已验证工单详情查询；
- 已验证不存在工单时的 404 处理；
- 已验证请求参数和必填字段校验；
- 已验证工单状态值校验；
- 已验证工单状态更新；
- 已验证不允许的状态流转；
- 已验证相关 HTTP 状态码和响应内容；
- 已回归验证原有基础接口，避免工单功能破坏已有健康检查和版本接口。

以上内容记录的是已经确认的测试范围和最终结果，不虚构当前记录中未保存的测试函数名称。

### 后续必须增加的测试

接入 MySQL 后至少需要增加：

- MySQL Repository 创建工单测试；
- MySQL Repository 查询和更新测试；
- 数据库连接失败时的错误处理测试；
- 数据库用户权限和最小权限验证；
- 数据表初始化或迁移验证；
- 应用或容器重启后的数据持久化测试；
- 多个 Gunicorn Worker 读取同一份工单数据的测试；
- `/readyz` 对数据库依赖的就绪检查测试；
- MySQL 不可用时 `/readyz` 返回非就绪状态的测试；
- Docker 镜像构建和容器启动测试；
- app-server 远端部署后的接口验收；
- WSL 跨主机访问验收。

### 验收边界

- `15 passed` 证明内存版工单 API 检查点通过；
- `15 passed` 不代表 MySQL 持久化已经完成；
- `15 passed` 不代表本地 `v0.2.0` 已经部署到 app-server；
- 本地单元测试不能替代数据库集成测试；
- 数据库集成测试不能替代容器和远端部署验收；
- MySQL 持久化、就绪检查、重启验证和远端部署均通过后，才能判断完整 `v0.2.0` 是否达到完成标准；
- 后续修复业务缺陷时，应同时增加或更新相应的自动化测试。

---
