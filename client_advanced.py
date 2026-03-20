import xmlrpc.client
import time


def call_with_retry(proxy, method_name, *args, max_retries=3, timeout=5, **kwargs):
    """
    带重试机制的RPC调用
    
    Args:
        proxy: RPC代理对象
        method_name: 方法名
        max_retries: 最大重试次数
        timeout: 超时时间（秒）
        *args: 方法参数
        **kwargs: 其他参数
    """
    retry_count = 0
    last_error = None
    
    while retry_count <= max_retries:
        try:
            method = getattr(proxy, method_name)
            result = method(*args, **kwargs)
            if retry_count > 0:
                print(f"    ✓ 第{retry_count}次重试成功！")
            return result
            
        except ConnectionRefusedError as e:
            last_error = e
            retry_count += 1
            if retry_count <= max_retries:
                print(f"    ✗ 连接失败，第{retry_count}次重试中... (等待{timeout}秒)")
                time.sleep(timeout)
            else:
                print(f"    ✗ 已达到最大重试次数({max_retries})，放弃调用")
                
        except Exception as e:
            last_error = e
            print(f"    ✗ 调用出错: {e}")
            break
    
    raise last_error


def main():
    print("=" * 60)
    print("RPC扩展实验 - 网络故障模拟与重试机制")
    print("=" * 60)
    
    print("\n说明:")
    print("1. 请先启动服务器 (server.py)")
    print("2. 在调用过程中可以关闭服务器来模拟网络故障")
    print("3. 客户端会自动重试最多3次")
    print("4. 重启服务器后，客户端可以恢复调用\n")
    
    try:
        print("正在连接到RPC服务器...")
        proxy = xmlrpc.client.ServerProxy("http://localhost:8000")
        print("连接成功！\n")
        
        print("-" * 60)
        print("测试1: 正常调用")
        print("-" * 60)
        result = call_with_retry(proxy, 'add', 100, 200)
        print(f"调用结果: add(100, 200) = {result}\n")
        
        print("-" * 60)
        print("测试2: 模拟网络故障")
        print("-" * 60)
        print("提示: 现在可以关闭服务器进程来模拟网络故障")
        print("      (按Enter键继续，或在5秒内关闭服务器)")
        time.sleep(5)
        
        try:
            result = call_with_retry(proxy, 'toUpperCase', 'test string', max_retries=3, timeout=2)
            print(f"调用结果: toUpperCase('test string') = {result}\n")
        except Exception as e:
            print(f"最终失败: {e}")
            print("\n提示: 现在可以重启服务器，然后按Enter键继续测试恢复功能")
            input("按Enter键继续...")
            
            print("\n尝试恢复连接...")
            try:
                result = call_with_retry(proxy, 'add', 50, 50, max_retries=3, timeout=2)
                print(f"恢复成功！调用结果: add(50, 50) = {result}\n")
            except Exception as e:
                print(f"恢复失败: {e}\n")
        
        print("-" * 60)
        print("测试3: 超时控制测试")
        print("-" * 60)
        print("提示: 可以在调用过程中关闭服务器来测试超时")
        try:
            result = call_with_retry(proxy, 'add', 1, 1, max_retries=2, timeout=1)
            print(f"调用结果: add(1, 1) = {result}\n")
        except Exception as e:
            print(f"超时测试失败: {e}\n")
        
        print("=" * 60)
        print("扩展测试完成！")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print(f"\n发生错误: {e}")


if __name__ == "__main__":
    main()
