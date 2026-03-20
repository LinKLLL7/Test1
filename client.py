import xmlrpc.client
import time


def add_local(a, b):
    return a + b


def toUpperCase_local(s):
    return s.upper()


def main():
    print("=" * 60)
    print("RPC远程过程调用实验 - 客户端")
    print("=" * 60)
    
    try:
        print("\n正在连接到RPC服务器...")
        proxy = xmlrpc.client.ServerProxy("http://localhost:8000")
        
        print("连接成功！\n")
        
        print("-" * 60)
        print("测试1: RPC调用 add(10, 20)")
        print("-" * 60)
        start_time = time.time()
        result_rpc = proxy.add(10, 20)
        rpc_time = time.time() - start_time
        print(f"RPC调用结果: {result_rpc}")
        print(f"RPC调用耗时: {rpc_time:.6f}秒")
        
        start_time = time.time()
        result_local = add_local(10, 20)
        local_time = time.time() - start_time
        print(f"本地调用结果: {result_local}")
        print(f"本地调用耗时: {local_time:.6f}秒")
        if local_time > 0:
            print(f"性能差异: {rpc_time/local_time:.2f}倍")
        else:
            print(f"性能差异: RPC调用比本地调用慢约{rpc_time:.6f}秒")
        
        print("\n" + "-" * 60)
        print("测试2: RPC调用 toUpperCase('hello world')")
        print("-" * 60)
        start_time = time.time()
        result_rpc = proxy.toUpperCase('hello world')
        rpc_time = time.time() - start_time
        print(f"RPC调用结果: {result_rpc}")
        print(f"RPC调用耗时: {rpc_time:.6f}秒")
        
        start_time = time.time()
        result_local = toUpperCase_local('hello world')
        local_time = time.time() - start_time
        print(f"本地调用结果: {result_local}")
        print(f"本地调用耗时: {local_time:.6f}秒")
        if local_time > 0:
            print(f"性能差异: {rpc_time/local_time:.2f}倍")
        else:
            print(f"性能差异: RPC调用比本地调用慢约{rpc_time:.6f}秒")
        
        print("\n" + "-" * 60)
        print("测试3: 多次调用测试")
        print("-" * 60)
        for i in range(3):
            print(f"\n第{i+1}次调用:")
            start_time = time.time()
            result = proxy.add(i*10, i*20)
            rpc_time = time.time() - start_time
            print(f"  RPC调用 add({i*10}, {i*20}) = {result}, 耗时: {rpc_time:.6f}秒")
            
            start_time = time.time()
            result = add_local(i*10, i*20)
            local_time = time.time() - start_time
            print(f"  本地调用 add({i*10}, {i*20}) = {result}, 耗时: {local_time:.6f}秒")
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        
    except ConnectionRefusedError:
        print("\n错误: 无法连接到RPC服务器！")
        print("请确保服务器正在运行（运行 server.py）")
    except Exception as e:
        print(f"\n发生错误: {e}")


if __name__ == "__main__":
    main()
