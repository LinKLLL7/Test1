# RPC远程过程调用实验

## 实验文件说明

### 核心文件
- **server.py** - RPC服务端，提供add和toUpperCase两个远程方法
- **client.py** - 基础客户端，演示RPC调用与本地调用的对比
- **client_advanced.py** - 扩展客户端，包含网络故障模拟和重试机制
- **Wireshark抓包分析指南.md** - 详细的Wireshark使用和数据分析指南

## 快速开始

### 1. 启动服务端
打开第一个终端窗口，运行：
```bash
python server.py
```

### 2. 运行基础客户端
打开第二个终端窗口，运行：
```bash
python client.py
```

### 3. 运行扩展客户端（网络故障模拟）
```bash
python client_advanced.py
```

## 实验步骤

### 基础实验
1. 启动服务端和客户端
2. 观察RPC调用和本地调用的性能差异
3. 使用Wireshark抓包分析通信过程

### 扩展实验
1. 运行client_advanced.py
2. 在调用过程中关闭服务端进程模拟网络故障
3. 观察客户端的重试机制
4. 重启服务端，观察恢复过程

## Wireshark抓包

### 设置过滤器
```
tcp.port == 8000
```

### 关键观察点
- HTTP POST请求（RPC调用）
- XML格式的请求数据（方法名、参数）
- HTTP 200 OK响应
- XML格式的响应数据（返回值）

详细说明请参考 [Wireshark抓包分析指南.md](file:///e:/Computer/School/Vs%20code/Distributed%20System/test1%20solo/Wireshark抓包分析指南.md)

## 代码说明

### 服务端核心代码 (server.py)
```python
# 创建RPC服务器
server = SimpleXMLRPCServer(('localhost', 8000))

# 注册远程方法
server.register_function(add, 'add')
server.register_function(toUpperCase, 'toUpperCase')

# 启动服务器
server.serve_forever()
```

### 客户端核心代码 (client.py)
```python
# 创建RPC代理
proxy = xmlrpc.client.ServerProxy("http://localhost:8000")

# 调用远程方法
result = proxy.add(10, 20)

# 本地调用对比
result = add_local(10, 20)
```

### 重试机制核心代码 (client_advanced.py)
```python
def call_with_retry(proxy, method_name, *args, max_retries=3, timeout=5):
    retry_count = 0
    while retry_count <= max_retries:
        try:
            method = getattr(proxy, method_name)
            result = method(*args, **kwargs)
            return result
        except ConnectionRefusedError:
            retry_count += 1
            time.sleep(timeout)
```

## 实验报告要点

### 核心代码说明
1. **服务端**: 使用SimpleXMLRPCServer创建服务器，注册函数
2. **客户端**: 使用ServerProxy连接服务器，调用远程方法
3. **序列化**: XML-RPC自动处理参数和返回值的XML序列化

### 运行截图
- 服务端启动成功
- 客户端成功调用远程方法
- 性能对比数据

### 抓包分析
- 请求包：HTTP POST + XML格式的方法调用
- 响应包：HTTP 200 OK + XML格式的返回值
- 分析协议头、方法名、参数、返回值

### 对比分析
| 维度 | 本地调用 | RPC调用 |
|------|---------|---------|
| 地址空间 | 同一进程 | 不同进程/机器 |
| 参数传递 | 直接传递 | 序列化后传输 |
| 性能开销 | 极小 | 网络延迟+序列化 |
| 可靠性 | 高 | 可能因网络故障失败 |

## 注意事项

1. 确保端口8000未被占用
2. 运行客户端前必须先启动服务端
3. Wireshark需要管理员权限
4. 抓包时选择正确的网络接口（Loopback或对应网卡）

## 扩展实验

### 网络故障模拟
- 关闭服务端进程
- 观察客户端异常
- 测试重试机制

### 性能测试
- 多次调用统计平均耗时
- 对比不同参数大小的性能差异
- 测试并发调用

### 不同RPC框架对比
- gRPC（HTTP/2 + Protobuf）
- RMI（Java）
- dnode（Node.js）
