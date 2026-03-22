# 导入XML-RPC客户端模块
import xmlrpc.client
# 导入时间模块，用于性能测试
import time


# 本地加法函数，用于与RPC调用进行性能对比
def add_local(a, b):
    return a + b


# 本地字符串大写转换函数，用于与RPC调用进行性能对比
def toUpperCase_local(s):
    return s.upper()


# 主函数，执行RPC调用与本地调用的对比测试
def main():
    print("=" * 60)
    print("RPC远程过程调用实验 - 客户端")
    print("=" * 60)
    
    try:
        # 连接到RPC服务器
        print("\n正在连接到RPC服务器...")
        # 创建ServerProxy对象，建立与服务器的连接
        # 参数为服务器的URL地址
        proxy = xmlrpc.client.ServerProxy("http://localhost:8000")
        
        print("连接成功！\n")
        
        # 测试1: 对比RPC调用与本地调用的性能（加法运算）
        print("-" * 60)
        print("测试1: RPC调用 add(10, 20)")
        print("-" * 60)
        
        # 记录RPC调用开始时间
        start_time = time.time()
        # 通过proxy对象调用远程add方法
        # 客户端会自动处理参数序列化、网络传输、响应解析等细节
        result_rpc = proxy.add(10, 20)
        # 计算RPC调用耗时
        rpc_time = time.time() - start_time
        print(f"RPC调用结果: {result_rpc}")
        print(f"RPC调用耗时: {rpc_time:.6f}秒")
        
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
            print(f"性能差异: RPC调用比本地调用慢约{rpc_time:.6f}秒")
        
        # 测试2: 对比RPC调用与本地调用的性能（字符串处理）
        print("\n" + "-" * 60)
        print("测试2: RPC调用 toUpperCase('hello world')")
        print("-" * 60)
        
        start_time = time.time()
        # RPC调用字符串大写转换方法
        result_rpc = proxy.toUpperCase('hello world')
        rpc_time = time.time() - start_time
        print(f"RPC调用结果: {result_rpc}")
        print(f"RPC调用耗时: {rpc_time:.6f}秒")
        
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
            print(f"性能差异: RPC调用比本地调用慢约{rpc_time:.6f}秒")
        
        # 测试3: 多次调用测试，观察性能稳定性
        print("\n" + "-" * 60)
        print("测试3: 多次调用测试")
        print("-" * 60)
        
        for i in range(3):
            print(f"\n第{i+1}次调用:")
            
            # RPC调用测试
            start_time = time.time()
            result = proxy.add(i*10, i*20)
            rpc_time = time.time() - start_time
            print(f"  RPC调用 add({i*10}, {i*20}) = {result}, 耗时: {rpc_time:.6f}秒")
            
            # 本地调用测试
            start_time = time.time()
            result = add_local(i*10, i*20)
            local_time = time.time() - start_time
            print(f"  本地调用 add({i*10}, {i*20}) = {result}, 耗时: {local_time:.6f}秒")
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        
    # 处理服务器连接失败的异常
    except ConnectionRefusedError:
        print("\n错误: 无法连接到RPC服务器！")
        print("请确保服务器正在运行（运行 server.py）")
    # 处理其他可能的异常
    except Exception as e:
        print(f"\n发生错误: {e}")


# 程序入口点
if __name__ == "__main__":
    main()
