# RPC远程过程调用实验

## 实验文件说明

### 核心文件
- **server.py** - XML-RPC服务端，提供add和toUpperCase两个远程方法
- **client.py** - 基础XML-RPC客户端，演示RPC调用与本地调用的对比
- **client_advanced.py** - 扩展XML-RPC客户端，包含网络故障模拟和重试机制
- **server_jsonrpc.py** - JSON-RPC服务端，实现与XML-RPC相同的功能
- **client_jsonrpc.py** - JSON-RPC客户端，演示JSON-RPC调用
- **test_xmlrpc_retry.py** - XML-RPC重试机制测试脚本
- **test_jsonrpc.py** - JSON-RPC测试脚本
- **test_imports.py** - 模块导入测试脚本
- **Wireshark抓包分析指南.md** - 详细的Wireshark使用和数据分析指南

## 快速开始

### 1. 启动XML-RPC服务端
打开第一个终端窗口，运行：
```bash
py server.py
```

### 2. 运行基础XML-RPC客户端
打开第二个终端窗口，运行：
```bash
py client.py
```

### 3. 运行扩展XML-RPC客户端（网络故障模拟）
```bash
py client_advanced.py
```

### 4. 启动JSON-RPC服务端
```bash
py server_jsonrpc.py
```

### 5. 运行JSON-RPC客户端
```bash
py client_jsonrpc.py
```

## 实验步骤

### 基础实验
1. 启动服务端和客户端
2. 观察RPC调用和本地调用的性能差异
3. 使用Wireshark抓包分析通信过程

### 扩展实验
1. **网络故障模拟**：
   - 运行`client_advanced.py`
   - 在调用过程中关闭服务端进程模拟网络故障
   - 观察客户端的重试机制和超时控制
   - 重启服务端，观察网络恢复后的调用

2. **框架对比实验**：
   - 分别启动并测试XML-RPC和JSON-RPC
   - 使用Wireshark抓包分析两种框架的通信差异
   - 对比XML和JSON格式的数据传输效率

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
def call_with_retry(proxy, method_name, *args, max_retries=3, retry_timeout=5, call_timeout=5):
    """
    带重试机制和超时控制的RPC调用函数
    """
    retry_count = 0
    last_error = None
    
    while retry_count <= max_retries:
        try:
            # 为每次调用创建带有指定超时时间的传输对象和代理
            timeout_transport = create_timeout_transport(timeout=call_timeout)
            if timeout_transport:
                retry_proxy = xmlrpc.client.ServerProxy("http://localhost:8000", transport=timeout_transport)
            else:
                retry_proxy = proxy
            
            method = getattr(retry_proxy, method_name)
            result = method(*args, **kwargs)
            
            if retry_count > 0:
                print(f"    ✓ 第{retry_count}次重试成功！")
            
            return result
        
        except ConnectionRefusedError as e:
            last_error = e
            retry_count += 1
            
            if retry_count <= max_retries:
                print(f"    ✗ 连接失败，第{retry_count}次重试中... (等待{retry_timeout}秒)")
                time.sleep(retry_timeout)
            else:
                print(f"    ✗ 已达到最大重试次数({max_retries})，放弃调用")
                
        except Exception as e:
            last_error = e
            print(f"    ✗ 调用出错: {e}")
            break
    
    raise last_error

# 创建带超时的XML-RPC传输对象
def create_timeout_transport(timeout=30):
    """
    创建带超时的XML-RPC传输对象
    """
    try:
        transport = xmlrpc.client.Transport()
        transport.timeout = timeout
        return transport
    except Exception as e:
        print(f"创建超时传输对象失败: {e}")
        return None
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
- **XML-RPC**：使用XML格式传输，支持多种数据类型
- **JSON-RPC**：使用JSON格式传输，数据更轻量，可读性更好
- **gRPC（HTTP/2 + Protobuf）**：高性能、跨语言的RPC框架
- **RMI（Java）**：Java语言特有的远程方法调用机制
- **dnode（Node.js）**：基于Node.js的异步RPC框架

#### XML-RPC与JSON-RPC对比
| 特性 | XML-RPC | JSON-RPC |
|------|---------|---------|
| 数据格式 | XML | JSON |
| 数据大小 | 较大 | 较小 |
| 可读性 | 一般 | 较好 |
| 传输效率 | 较低 | 较高 |
| 支持的数据类型 | 丰富 | 基本类型 |
| 实现复杂度 | 较高 | 较低 |
