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
