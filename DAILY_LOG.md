# 每日实施记录

## 2026-07-19

### 今日完成

1. 完成 app-server 基础环境确认；
2. 完成 app-server 静态 IP 验证；
3. 从 app-server 完整克隆创建 ops-server；
4. 完成 ops-server 克隆后身份去重；
5. 完成 ops-server 静态 IP 配置；
6. 完成 ops-server CPU 和内存调整；
7. 完成 app-server 与 ops-server 双节点 Ansible 纳管；
8. 创建 managed 父组；
9. 创建 group_vars 和 host_vars；
10. 修正变量目录位置；
11. 创建双节点统一巡检 Playbook；
12. 修复 Ansible Facts 变量弃用警告；
13. 完成统一巡检验证；
14. 归档早期放错位置的变量目录。

### 今日遇到的问题

#### 1. ops-server 克隆后可能与 app-server 发生 IP 冲突

原因：

完整克隆会复制原虚拟机的静态 IP 配置。

解决：

- app-server 暂时关机；
- ops-server 断开网卡；
- 离线修改主机名、machine-id、SSH 主机密钥和静态 IP；
- 确认 ops-server 使用 192.168.210.20 后再连接网络。

#### 2. Netplan 静态 IP 写错

错误写法：

    192.168.210.20./24

正确写法：

    192.168.210.20/24

解决：

使用 netplan generate 检查语法，再修正配置。

#### 3. grep 读取 Netplan 文件时 Permission denied

原因：

Netplan 配置文件属于 root 权限。

解决：

    sudo grep ...

#### 4. Ansible debug ad-hoc 命令参数被错误拆分

错误现象：

    Unsupported parameters for (debug) module: cidr, cpu, ip, mem, role

原因：

msg= 后面的内容包含空格，Ansible 将其拆成了多个参数。

解决：

使用 JSON 格式传参。

#### 5. Ansible Facts 变量出现弃用警告

旧写法：

    ansible_memtotal_mb

新写法：

    ansible_facts['memtotal_mb']

解决：

已将巡检 Playbook 中的内存变量改成新写法。

#### 6. 变量目录最初放错位置

最初位置：

    ansible/group_vars/
    ansible/host_vars/

最终有效位置：

    ansible/inventory/group_vars/
    ansible/inventory/host_vars/

解决：

将早期目录移动到：

    ansible/archive/

### 今日关键结果

    app-server : ok=21 changed=0 unreachable=0 failed=0
    ops-server : ok=21 changed=0 unreachable=0 failed=0

### 下一步

1. 创建 .gitignore；
2. 初始化 Git 仓库；
3. 提交阶段 1 成果；
4. 开始阶段 2：应用与 Docker Compose。

## 2026-07-21

### 今日完成

1. 继续完善 Ansible 自动化安装 Docker Engine 的 `docker_engine` Role；
2. 使用 `install_docker.yml --limit app-server` 在 app-server 上执行 Docker Engine 安装与验证；
3. 验证 Docker 仓库签名密钥的状态检查与条件执行逻辑，确认 `stat`、`register` 和 `when` 能够在密钥已存在时跳过重复下载；
4. 完成 Docker 基础运行环境检查，确认 app-server 可以正常执行镜像构建和容器运行；
5. 完成 Docker 镜像拉取及 Python 依赖下载过程中的网络问题排查；
6. 确认 Python 基础镜像 `python:3.12.13-slim-bookworm` 可以正常拉取；
7. 确认 Flask、Gunicorn 及相关 Python 依赖能够在镜像构建阶段正常下载和安装；
8. 核对现有 Flask 项目目录，确认 WSL 中的实际源码目录为 `~/ops-platform/app`；
9. 确认 app-server 上此前已经同步的构建目录为 `/home/opsadmin/ops-platform-build`；
10. 完成 Flask 配置拆分，通过 `config.py` 统一读取应用配置；
11. 完成 `APP_NAME`、`APP_VERSION` 等配置的 Docker Compose 环境变量注入；
12. 在镜像中安装 `PyMySQL==1.1.1`，作为后续数据库接入的提前准备；本日尚未部署 MySQL，也未完成数据库连接验收；
13. 执行 Python 源码语法检查，确认当前应用代码不存在语法错误；
14. 成功构建 Docker 镜像 `ops-platform-api:0.1.0`；
15. 成功启动 `ops-platform-api` 容器；
16. 完成宿主机端口 `5000` 到容器端口 `5000` 的映射；
17. 验证容器健康检查，容器运行状态为 `Up (healthy)`；
18. 在 app-server 本机访问 `/healthz`，返回 HTTP 200 和 `{"status":"healthy"}`；
19. 从 WSL 跨主机访问 app-server 上运行的 Docker 容器；
20. 完成 `/`、`/healthz`、`/readyz` 和 `/api/version` 四个接口的访问验证；
21. 确认所有接口均由 Gunicorn 正常响应，HTTP 状态码均为 200；
22. 完成 MiniOps `ops-platform-api v0.1.0` 的镜像构建、容器运行、健康检查及跨主机访问链路验收；
23. 明确后续业务方向：在现有 Flask API 基础上逐步开发轻量级运维工单管理系统；
24. 明确当前 app-server 只承担业务 API 容器运行职责，MySQL、Redis、监控、告警和日志组件后续在 ops-server 上分阶段部署。

### 今日遇到的问题

#### 1. WSL 执行 Docker Compose 时提示找不到 Docker

执行：

```bash
docker compose -f app/compose.yaml config
```

出现：

```text
Command 'docker' not found
```

原因：

WSL Ubuntu 当前没有安装 Docker。项目中的 Docker Engine 主要部署在 VMware 的 app-server 上，因此该报错不是 `compose.yaml` 的语法错误，而是命令执行环境选择错误。

处理：

- 暂时不要求在 WSL 中安装 Docker；
- WSL 继续作为代码维护、Git 管理和 Ansible 控制节点；
- Docker 镜像构建、容器运行和 Compose 验证在 app-server 上执行；
- 后续执行命令前先确认当前所在环境，避免混淆 WSL 与 VMware 虚拟机的职责。

#### 2. 最初检查了错误的 Flask 项目目录

最初检查的目录为：

```text
~/ops-platform/docker/app
```

该目录为空，因此一度误以为 Flask 项目文件缺失。

进一步检查后确认，WSL 中真正的 Flask 项目源码位于：

```text
~/ops-platform/app
```

app-server 上已经同步的构建目录位于：

```text
/home/opsadmin/ops-platform-build
```

处理：

- 后续统一以 `~/ops-platform/app` 作为 WSL 中的 Flask 源码目录；
- 以 `/home/opsadmin/ops-platform-build` 作为 app-server 上本次镜像构建目录；
- 不重复创建或覆盖现有 Flask 项目文件；
- 后续应统一项目目录结构，避免 `app/` 与 `docker/app/` 产生混淆。

#### 3. app-server 上最初不存在目标 Docker 镜像

执行：

```bash
docker image ls ops-platform-api
```

结果只有表头，没有镜像记录。

原因：

此前虽然已经将 Flask 源码同步到 app-server，但 `ops-platform-api:0.1.0` 镜像尚未成功构建，因此无法直接启动对应容器。

处理：

进入已有构建目录：

```bash
cd /home/opsadmin/ops-platform-build
```

重新执行镜像构建：

```bash
docker build --tag ops-platform-api:0.1.0 .
```

最终镜像构建成功，并能够正常启动容器。

#### 4. Docker 镜像拉取和 Python 依赖下载受网络状态影响

现象：

Docker 构建过程中需要拉取 Python 基础镜像，并从 Python 软件源下载 Flask、Gunicorn、PyMySQL 等依赖。网络不稳定时，可能出现拉取速度慢、连接超时或构建长时间停留的情况。

排查结果：

- `python:3.12.13-slim-bookworm` 基础镜像可以正常获取；
- Flask、Gunicorn、PyMySQL 等依赖可以正常下载；
- Dockerfile 和 `requirements.txt` 本身不存在阻止构建的配置错误；
- 最终镜像构建成功，说明本次构建链路已经打通。

处理结论：

后续如果再次出现类似问题，应先检查虚拟机网络、DNS、Docker Hub 访问和 Python 软件源连接情况，不应立即判断为 Dockerfile 语法错误。

#### 5. pip 安装依赖时出现 root 用户警告

镜像构建过程中，pip 提示使用 root 用户安装 Python 依赖可能带来权限或环境冲突风险。

原因：

Docker 镜像构建阶段默认使用 root 用户安装系统包和 Python 依赖，这是容器镜像构建中的常见方式。

处理：

Dockerfile 在完成依赖安装后通过：

```dockerfile
USER appuser
```

切换到普通用户运行 Gunicorn 和 Flask 应用。

因此，root 用户只用于镜像构建阶段的依赖安装，正式应用进程不会长期以 root 身份运行，该警告不影响当前容器运行验收。

#### 6. PyMySQL 已安装，但不能代表数据库接入完成

现象：

当前镜像已经安装：

```text
PyMySQL==1.1.1
```

但 ops-server 上的 MySQL 尚未正式部署，app-server 也尚未完成数据库连接验证。

处理结论：

- PyMySQL 仅作为后续数据库阶段的提前准备；
- 本日不能将“MySQL 部署完成”或“数据库接入完成”写入完成项；
- 后续需要在 ops-server 部署 MySQL，再配置 app-server 容器通过环境变量连接数据库；
- 完成真实连接、数据读写和异常场景验证后，才能验收数据库接入。

### 今日关键结果

#### 1. Docker 与应用部署结果

| 项目 | 验收结果 |
| --- | --- |
| Docker 目标服务器 | app-server（`192.168.210.10`） |
| Docker 镜像 | `ops-platform-api:0.1.0` |
| 本次验收镜像 ID | `28fce1f7f391` |
| 容器名称 | `ops-platform-api` |
| 本次验收容器 ID | `99fceb7dd35c` |
| 端口映射 | `5000:5000` |
| Python 基础镜像 | `python:3.12.13-slim-bookworm` |
| Web 应用框架 | Flask `3.1.3` |
| WSGI 应用服务器 | Gunicorn `26.0.0` |
| MySQL Python 驱动 | PyMySQL `1.1.1` |
| 容器运行状态 | `Up (healthy)` |
| Python 源码语法检查 | 通过 |
| Compose 环境变量注入 | 通过 |
| app-server 本机访问 | 通过 |
| WSL 到 app-server 跨主机访问 | 通过 |

镜像 ID 和容器 ID 是本次验收时的运行记录，后续重新构建镜像或重新创建容器后可能发生变化。

#### 2. 接口验收结果

| 接口 | 用途 | 验收结果 |
| --- | --- | --- |
| `/` | 返回应用基础信息 | HTTP 200 |
| `/healthz` | 应用存活状态检查 | HTTP 200，返回 `healthy` |
| `/readyz` | 应用就绪状态检查 | HTTP 200，返回 `ready` |
| `/api/version` | 查询应用名称、版本和环境信息 | HTTP 200，返回版本 `0.1.0` |

#### 3. 已验证的访问链路

```text
WSL Ubuntu
  ↓
VMware VMnet8 NAT 网络
  ↓
app-server:5000
  ↓
Docker 端口映射（5000:5000）
  ↓
Gunicorn
  ↓
Flask API
```

该链路验证说明：

- WSL 与 app-server 网络连通正常；
- app-server 的宿主机端口能够正常访问；
- Docker 端口映射配置正确；
- Gunicorn 能够正常监听容器内的服务端口；
- Flask 路由能够正常处理请求并返回结果。

#### 4. 当前架构职责

```text
WSL Ubuntu：
  Git 仓库维护
  Ansible 控制节点
  Flask 项目代码维护
  自动化脚本和 Playbook 编写

app-server：
  Docker Engine
  Flask API
  Gunicorn
  Docker Compose
  后续 Nginx

ops-server：
  后续分阶段部署 MySQL、Redis
  Prometheus、Grafana、Alertmanager
  Elasticsearch、Logstash、Kibana
```

app-server 与 ops-server 分离，是为了避免业务服务与数据库、缓存、监控、告警和日志组件长期混合部署，使节点职责更加清晰，也便于后续独立进行数据库备份、日志分析、监控告警和故障排查。

考虑到 ops-server 当前资源有限，MySQL、Redis、监控组件和完整 ELK 需要分阶段部署。在部署完整 ELK 前，应先评估 CPU、内存和磁盘占用，必要时增加资源或拆分新的节点。

#### 5. 当前阶段结论

1. MiniOps `ops-platform-api v0.1.0` 的源码、镜像、容器、健康检查和跨主机访问链路已经全部打通；
2. 当前版本属于最小业务服务的容器化部署验证版，不是最终的运维工单管理系统；
3. `/healthz`、`/readyz` 和 `/api/version` 将作为后续 Docker 健康检查、Nginx、Prometheus 和 Kubernetes 探针的基础接口继续保留；
4. 当前 Flask 后端业务功能较少，后续将逐步升级为轻量级运维工单管理系统；
5. 工单系统尚未开始正式编码，本日只完成业务方向和节点职责确认，不能计入已完成功能；
6. app-server 主要运行业务 API；MySQL、Redis、监控、告警和 ELK 计划在 ops-server 上分阶段部署；
7. WSL 继续作为代码维护、Ansible 控制和 Git 管理环境，不承担正式业务容器运行；
8. PyMySQL 已加入镜像，但 MySQL 部署、数据库连接和工单数据持久化仍属于后续工作。

当前阶段状态：

```text
阶段 1：双节点服务器及 Ansible 纳管
状态：已完成

阶段 2：MiniOps Web 服务与 Docker 容器化
状态：ops-platform-api v0.1.0 镜像构建、容器运行、
      健康检查和跨主机访问链路已完成

当前下一目标：
先整理并提交本阶段代码和文档，再完成工单系统设计，
随后在 ops-server 部署 MySQL，并逐步实现工单数据持久化。
```

### 下一步

1. 在 WSL Ubuntu 的 `~/ops-platform` 仓库中检查 Git 工作区变更；
2. 区分本阶段正式代码与数据库提前探索内容，避免直接执行 `git add .`；
3. 分批提交 Flask、Dockerfile、Docker Compose、配置拆分和当日文档；
4. 复核并定稿 `compose.yaml`，确保当前 app-server 只编排 API 服务；
5. 完成运维工单管理系统的数据模型设计；
6. 明确工单字段、优先级、状态流转规则及用户角色；
7. 完成工单创建、列表查询、详情查询、修改、删除和状态流转接口设计；
8. 在 ops-server 上分阶段部署并验证 MySQL；
9. 通过环境变量配置 app-server 容器连接 ops-server 上的 MySQL；
10. 增加工单数据持久化、数据库连通性检查和数据库就绪检查；
11. 完成 Windows CMD 到 app-server 容器服务的访问验证；
12. 后续接入 Nginx 反向代理，并为 Prometheus、ELK 和 Kubernetes 接入做好准备。

## 2026-07-24

### 今日完成

1. 开始开发 `ops-platform-api v0.2.0` 工单系统。
2. 完成 Ticket Model、Repository、Service 和 Flask API 分层。
3. 完成创建、列表、详情和状态更新四类工单接口。
4. 完成请求体、必填字段、优先级和状态校验。
5. 新增 15 项自动化测试，测试全部通过。
6. 将本地开发版本统一更新为 `0.2.0`。
7. 完成核心代码审查、暂存范围检查和 Git 格式检查。

### 验收结果

```text
自动化测试：15 项全部通过
核心代码审查：通过
本地开发版本：0.2.0
远端部署版本：仍为 0.1.0
