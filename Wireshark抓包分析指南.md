# Wireshark抓包分析指南

## 一、抓包准备

### 1. 安装Wireshark
- 从 https://www.wireshark.org/download.html 下载并安装Wireshark
- 安装时选择完整安装，包含Npcap驱动

### 2. 启动RPC服务器
```bash
python server.py
```
服务器将在 `http://localhost:8000` 上运行

### 3. 启动Wireshark
- 打开Wireshark
- 选择网络接口：
  - 如果客户端和服务端在同一台机器：选择"Loopback"或"Adapter for loopback traffic capture"
  - 如果在不同机器：选择对应的网卡（如Ethernet、Wi-Fi）

## 二、设置抓包过滤器

### 方法1：实时过滤器
在Wireshark顶部的过滤器栏输入：
```
tcp.port == 8000
```

### 方法2：捕获过滤器
在开始抓包前设置：
```
Capture -> Options -> 在"Capture Filter"中输入：tcp port 8000
```

## 三、开始抓包

1. 点击蓝色鲨鱼图标（开始抓包）
2. 运行客户端程序：
```bash
python client.py
```
3. 观察Wireshark中捕获的数据包
4. 点击红色方块图标（停止抓包）

## 四、数据包分析

### 请求包分析（HTTP POST）

找到第一个HTTP POST请求包，右键选择"Follow -> TCP Stream"可以看到完整的通信内容。

**请求包结构：**
```
POST /RPC2 HTTP/1.1
Host: localhost:8000
Accept-Encoding: gzip
Content-Type: text/xml
User-Agent: xmlrpclib.py/1.0.1 (by www.pythonware.com)
Content-Length: 162

<?xml version='1.0'?>
<methodCall>
  <methodName>add</methodName>
  <params>
    <param>
      <value><int>10</int></value>
    </param>
    <param>
      <value><int>20</int></value>
    </param>
  </params>
</methodCall>
```

**关键字段说明：**
- `POST /RPC2`: HTTP方法，RPC使用POST请求
- `Content-Type: text/xml`: 表示使用XML格式传输数据
- `<methodName>add</methodName>`: 要调用的远程方法名
- `<param>`: 方法参数，每个参数用`<value>`标签包裹
- `<int>10</int>`: 参数类型和值

### 响应包分析（HTTP 200 OK）

**响应包结构：**
```
HTTP/1.0 200 OK
Server: BaseHTTP/0.6 Python/3.x.x
Date: Fri, 20 Mar 2026 10:00:00 GMT
Content-type: text/xml
Content-length: 128

<?xml version='1.0'?>
<methodResponse>
  <params>
    <param>
      <value><int>30</int></value>
    </param>
  </params>
</methodResponse>
```

**关键字段说明：**
- `HTTP/1.0 200 OK`: 成功响应状态码
- `<methodResponse>`: 方法响应标签
- `<value><int>30</int></value>`: 返回值，类型为int，值为30

## 五、不同方法调用的抓包示例

### 1. add(10, 20) 调用

**请求：**
```xml
<methodCall>
  <methodName>add</methodName>
  <params>
    <param><value><int>10</int></value></param>
    <param><value><int>20</int></value></param>
  </params>
</methodCall>
```

**响应：**
```xml
<methodResponse>
  <params>
    <param><value><int>30</int></value></param>
  </params>
</methodResponse>
```

### 2. toUpperCase('hello world') 调用

**请求：**
```xml
<methodCall>
  <methodName>toUpperCase</methodName>
  <params>
    <param><value><string>hello world</string></value></param>
  </params>
</methodCall>
```

**响应：**
```xml
<methodResponse>
  <params>
    <param><value><string>HELLO WORLD</string></value></param>
  </params>
</methodResponse>
```

## 六、错误响应分析

如果调用失败，响应会包含`<fault>`标签：

```xml
<methodResponse>
  <fault>
    <value>
      <struct>
        <member>
          <name>faultCode</name>
          <value><int>1</int></value>
        </member>
        <member>
          <name>faultString</name>
          <value><string>method not found</string></value>
        </member>
      </struct>
    </value>
  </fault>
</methodResponse>
```

## 七、抓包截图要点

在实验报告中需要截图以下内容：

1. **Wireshark主界面**
   - 显示过滤器设置
   - 显示捕获的数据包列表

2. **请求包详细信息**
   - 展开HTTP层，显示请求头
   - 展开数据部分，显示XML格式的调用内容

3. **响应包详细信息**
   - 展开HTTP层，显示响应状态
   - 展开数据部分，显示XML格式的返回值

4. **TCP Stream完整对话**
   - 使用"Follow TCP Stream"功能
   - 显示完整的请求-响应对话

## 八、实验报告中的分析要点

### 1. 协议分析
- RPC基于HTTP协议传输
- 使用XML格式进行数据序列化
- 请求和响应都遵循XML-RPC规范

### 2. 数据传输内容
- 请求包含：方法名、参数类型、参数值
- 响应包含：返回值类型、返回值
- 所有数据都经过XML编码

### 3. 网络开销
- 每次RPC调用至少需要2个数据包（请求+响应）
- XML编码增加了数据大小
- HTTP头部增加了额外开销

### 4. 与本地调用的对比
| 维度 | 本地调用 | RPC调用 |
|------|---------|---------|
| 地址空间 | 同一进程 | 不同进程/机器 |
| 参数传递 | 直接传递（可引用） | 序列化后传输（值传递） |
| 性能 | 纳秒/微秒级 | 毫秒级（网络延迟+序列化） |
| 可靠性 | 几乎不会失败 | 可能因网络故障失败 |

## 九、常见问题

### Q1: 看不到数据包？
- 确保选择了正确的网络接口
- 检查过滤器设置是否正确
- 确保在运行客户端前开始抓包

### Q2: 只看到TCP握手，没有HTTP数据？
- 可能是加密连接（本实验使用明文HTTP）
- 检查是否使用了正确的端口（8000）

### Q3: 数据包显示乱码？
- 确保选择了正确的解码方式
- 右键数据包 -> "Decode As" -> 选择HTTP

## 十、扩展实验建议

1. **对比不同RPC框架**
   - 使用gRPC（基于HTTP/2和Protobuf）
   - 对比数据包大小和传输效率

2. **网络延迟测试**
   - 使用工具模拟网络延迟
   - 观察RPC调用的超时行为

3. **并发调用测试**
   - 同时发起多个RPC调用
   - 分析TCP连接的复用情况
