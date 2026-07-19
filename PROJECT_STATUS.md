# 项目状态记录

## 项目名称

基于 Ansible、Docker 与 Kubernetes 的云原生应用自动化运维及可靠性保障平台

## 当前日期

2026-07-19

## 当前阶段

阶段 1：Linux 多节点与 Ansible 自动化管理收尾

## 当前整体进度

约 15%～20%

## 当前架构

    Windows 11
    │
    ├── WSL 2 Ubuntu 24.04
    │   ├── 用户：liuhaiyan
    │   ├── 角色：Ansible 控制节点
    │   └── 项目目录：/home/liuhaiyan/ops-platform
    │
    └── VMware VMnet8 NAT
        │
        ├── app-server
        │   ├── IP：192.168.210.10
        │   ├── CPU：2 核
        │   ├── 内存：2 GB
        │   └── 角色：应用服务器
        │
        └── ops-server
            ├── IP：192.168.210.20
            ├── CPU：4 核
            ├── 内存：4 GB
            └── 角色：数据库、监控和日志服务器

## 已完成内容

### 控制节点

- WSL Ubuntu 24.04 安装完成
- WSL 资源限制完成：2 CPU、2 GB 内存、2 GB Swap
- Git、SSH、Python、pipx 等基础工具完成
- ansible-core 2.21.2 安装完成
- 项目目录结构创建完成

### app-server

- Ubuntu Server 24.04 安装完成
- SSH 服务启用
- SSH 免密登录完成
- sudo 免密完成
- LVM 根分区扩容到约 28 GB
- 基础软件安装完成
- 时区配置为 Asia/Shanghai
- 固定 IP 配置为 192.168.210.10
- Ansible 纳管完成
- 基础快照完成

### ops-server

- 通过 app-server 完整克隆创建
- 主机名修改为 ops-server
- machine-id 重新生成
- SSH 主机密钥重新生成
- 固定 IP 配置为 192.168.210.20
- CPU 调整为 4 核
- 内存调整为 4 GB
- Ansible 纳管完成
- 基础快照完成

### Ansible

- Inventory 已配置
- managed 父组已创建
- group_vars 与 host_vars 已整理到 ansible/inventory/ 下
- 统一巡检 Playbook 已创建
- 双节点基线检查通过
- 旧变量目录已移动到 ansible/archive/

## 当前 Inventory

    [control]
    localhost ansible_connection=local ansible_python_interpreter=/usr/bin/python3

    [app]
    app-server ansible_host=192.168.210.10 ansible_user=opsadmin ansible_python_interpreter=/usr/bin/python3

    [ops]
    ops-server ansible_host=192.168.210.20 ansible_user=opsadmin ansible_python_interpreter=/usr/bin/python3

    [managed:children]
    app
    ops

## 当前有效变量目录

    ansible/inventory/group_vars/
    ansible/inventory/host_vars/

## 当前关键验证命令

    ansible managed -m ping
    ansible-playbook ansible/playbooks/check_managed_servers.yml

## 当前验证结果

    app-server : ok=21 changed=0 unreachable=0 failed=0
    ops-server : ok=21 changed=0 unreachable=0 failed=0

## 阶段 1 剩余任务

- 创建项目文档
- 创建 .gitignore
- 初始化 Git 仓库
- 完成第一次 Git 提交
- 可选：将静态网络 Playbook 进一步改造成通用版本

## 下一阶段

阶段 2：应用与 Docker Compose

计划内容：

- Flask 应用
- Gunicorn
- Nginx
- MySQL
- Redis
- Dockerfile
- Docker Compose
- 健康检查接口
- 应用日志
