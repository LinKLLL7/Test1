# 导入标准库模块
import json
import urllib.request
import urllib.error
import time


# 本地加法函数，用于与RPC调用进行性能对比
def add_local(a, b):
    """
    本地加法函数
    
    Args:
        a: 第一个加数
        b: 第二个加数
    
    Returns:
        a和b的和
    """
    return a + b


# 本地字符串大写转换函数，用于与RPC调用进行性能对比
def toUpperCase_local(s):
    """
    本地字符串大写转换函数
    
    Args:
        s: 要转换的字符串
    
    Returns:
        转换为大写后的字符串
    """
    return s.upper()


# JSON-RPC客户端类
class JSONRPCClient:
    """
    简单的JSON-RPC客户端实现
    使用标准库urllib进行HTTP通信
    """
    
    def __init__(self, url):
        """
        初始化JSON-RPC客户端
        
        Args:
            url: JSON-RPC服务器的URL地址
        """
        self.url = url
        self.request_id = 0
    
    def call(self, method_name, *params):
        """
        调用远程方法
        
        Args:
            method_name: 方法名
            *params: 方法参数
        
        Returns:
            远程方法的返回结果
        
        Raises:
            Exception: 如果调用失败
        """
        # 生成唯一的请求ID
        self.request_id += 1
        
        # 构建JSON-RPC请求
        request_data = {
            'jsonrpc': '2.0',
            'method': method_name,
            'params': params,
            'id': self.request_id
        }
        
        # 将请求转换为JSON字符串
        request_json = json.dumps(request_data).encode('utf-8')
        
        # 创建HTTP请求
        req = urllib.request.Request(
            self.url,
            data=request_json,
            headers={'Content-Type': 'application/json'}
        )
        
        try:
            # 发送请求并获取响应
            with urllib.request.urlopen(req) as response:
                response_data = response.read().decode('utf-8')
                response_json = json.loads(response_data)
                
                # 检查是否有错误
                if 'error' in response_json:
                    raise Exception(f"RPC Error: {response_json['error']}")
                
                # 返回结果
                return response_json['result']
                
        except urllib.error.URLError as e:
            raise Exception(f"Connection Error: {e}")


# 主函数，执行RPC调用与本地调用的对比测试
def main():
    print("=" * 60)
    print("JSON-RPC远程过程调用实验 - 客户端")
    print("=" * 60)
    
    try:
        # 连接到RPC服务器
        print("\n正在连接到JSON-RPC服务器...")
        # 创建JSON-RPC客户端实例
        client = JSONRPCClient("http://localhost:8001")
        
        print("连接成功！\n")
        
        # 测试1: 对比RPC调用与本地调用的性能（加法运算）
        print("-" * 60)
        print("测试1: JSON-RPC调用 add(10, 20)")
        print("-" * 60)
        
        # 记录RPC调用开始时间
        start_time = time.time()
        # 通过client对象调用远程add方法
        # 客户端会自动处理参数序列化、网络传输、响应解析等细节
        result_rpc = client.call('add', 10, 20)
        # 计算RPC调用耗时
        rpc_time = time.time() - start_time
        print(f"JSON-RPC调用结果: {result_rpc}")
        print(f"JSON-RPC调用耗时: {rpc_time:.6f}秒")
        
        # 记录本地调用开始时间
        start_time = time.time()
        # 直接调用本地add_local函数
        result_local = add_local(10, 20)
        # 计算本地调用耗时
        local_time = time.time() - start_time
        print(f"本地调用结果: {result_local}")
        print(f"本地调用耗时: {local_time:.6f}秒")
        
        # 计算并打印性能差异
        if local_time > 0:
            print(f"性能差异: {rpc_time/local_time:.2f}倍")
        else:
            print(f"性能差异: JSON-RPC调用比本地调用慢约{rpc_time:.6f}秒")
        
        # 测试2: 对比RPC调用与本地调用的性能（字符串处理）
        print("\n" + "-" * 60)
        print("测试2: JSON-RPC调用 toUpperCase('hello world')")
        print("-" * 60)
        
        start_time = time.time()
        # RPC调用字符串大写转换方法
        result_rpc = client.call('toUpperCase', 'hello world')
        rpc_time = time.time() - start_time
        print(f"JSON-RPC调用结果: {result_rpc}")
        print(f"JSON-RPC调用耗时: {rpc_time:.6f}秒")
        
        start_time = time.time()
        # 本地调用字符串大写转换
        result_local = toUpperCase_local('hello world')
        local_time = time.time() - start_time
        print(f"本地调用结果: {result_local}")
        print(f"本地调用耗时: {local_time:.6f}秒")
        
        # 计算并打印性能差异
        if local_time > 0:
            print(f"性能差异: {rpc_time/local_time:.2f}倍")
        else:
            print(f"性能差异: JSON-RPC调用比本地调用慢约{rpc_time:.6f}秒")
        
        # 测试3: 多次调用测试，观察性能稳定性
        print("\n" + "-" * 60)
        print("测试3: 多次调用测试")
        print("-" * 60)
        
        for i in range(3):
            print(f"\n第{i+1}次调用:")
            
            # RPC调用测试
            start_time = time.time()
            result = client.call('add', i*10, i*20)
            rpc_time = time.time() - start_time
            print(f"  JSON-RPC调用 add({i*10}, {i*20}) = {result}, 耗时: {rpc_time:.6f}秒")
            
            # 本地调用测试
            start_time = time.time()
            result = add_local(i*10, i*20)
            local_time = time.time() - start_time
            print(f"  本地调用 add({i*10}, {i*20}) = {result}, 耗时: {local_time:.6f}秒")
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        
    # 处理服务器连接失败的异常
    except urllib.error.URLError:
        print("\n错误: 无法连接到JSON-RPC服务器！")
        print("请确保服务器正在运行（运行 server_jsonrpc.py）")
    # 处理其他可能的异常
    except Exception as e:
        print(f"\n发生错误: {e}")


# 程序入口点
if __name__ == "__main__":
    main()