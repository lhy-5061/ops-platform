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

这样可以避免误操作控制节点。
