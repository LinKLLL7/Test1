# 导入XML-RPC客户端模块
import xmlrpc.client
# 导入时间模块，用于实现重试延迟
import time
# 导入socket模块，用于设置超时
try:
    import socket
except ImportError:
    pass


# 创建带超时的XML-RPC传输对象
def create_timeout_transport(timeout=30):
    """
    创建带超时的XML-RPC传输对象
    
    Args:
        timeout: 超时时间（秒）
        
    Returns:
        带超时的XML-RPC传输对象
    """
    try:
        # 创建HTTP传输对象
        transport = xmlrpc.client.Transport()
        # 设置超时
        transport.timeout = timeout
        return transport
    except Exception as e:
        print(f"创建超时传输对象失败: {e}")
        # 降级到普通传输
        return None


# 带重试机制和超时控制的RPC调用函数
def call_with_retry(proxy, method_name, *args, max_retries=3, retry_timeout=5, call_timeout=5, **kwargs):
    """
    带重试机制和超时控制的RPC调用函数
    当遇到网络故障或连接失败时，会自动重试调用
    
    Args:
        proxy: RPC代理对象，用于与服务器通信
        method_name: 要调用的远程方法名（字符串）
        max_retries: 最大重试次数，默认3次
        retry_timeout: 重试间隔时间（秒），默认5秒
        call_timeout: 单次调用超时时间（秒），默认5秒
        *args: 传递给远程方法的位置参数
        **kwargs: 传递给远程方法的关键字参数
    
    Returns:
        远程方法的返回结果
    
    Raises:
        如果达到最大重试次数仍失败，则抛出最后一次的异常
    """
    retry_count = 0  # 重试计数器，记录已重试次数
    last_error = None  # 记录最后一次发生的错误
    
    # 循环尝试调用，直到成功或达到最大重试次数
    while retry_count <= max_retries:
        try:
            # 为每次调用创建带有指定超时时间的传输对象和代理
            # 这样可以确保每次调用的超时时间是我们预期的
            timeout_transport = create_timeout_transport(timeout=call_timeout)
            
            # 如果成功创建了带超时的传输对象，则使用它创建新的代理
            if timeout_transport:
                retry_proxy = xmlrpc.client.ServerProxy("http://localhost:8000", transport=timeout_transport)
            else:
                # 如果创建超时传输对象失败，则使用原代理
                retry_proxy = proxy
            
            # 动态获取远程方法对象
            method = getattr(retry_proxy, method_name)
            
            # 调用远程方法并获取结果
            result = method(*args, **kwargs)
            
            # 如果是重试后成功，打印重试信息
            if retry_count > 0:
                print(f"    ✓ 第{retry_count}次重试成功！")
            
            return result  # 返回调用结果
            
        # 处理连接被拒绝的异常（如服务器未启动或网络故障）
        except ConnectionRefusedError as e:
            last_error = e
            retry_count += 1  # 重试次数加1
            
            # 如果未达到最大重试次数，继续重试
            if retry_count <= max_retries:
                print(f"    ✗ 连接失败，第{retry_count}次重试中... (等待{retry_timeout}秒)")
                time.sleep(retry_timeout)  # 等待指定时间后重试
            else:
                print(f"    ✗ 已达到最大重试次数({max_retries})，放弃调用")
                
        # 处理其他类型的异常
        except Exception as e:
            last_error = e
            print(f"    ✗ 调用出错: {e}")
            break  # 非连接异常，直接中断重试
    
    # 所有重试都失败，抛出最后一次的异常
    raise last_error


# 主函数，演示带重试机制的RPC调用
def main():
    print("=" * 60)
    print("RPC扩展实验 - 网络故障模拟与重试机制")
    print("=" * 60)
    
    # 打印实验说明
    print("\n说明:")
    print("1. 请先启动服务器 (server.py)")
    print("2. 在调用过程中可以关闭服务器来模拟网络故障")
    print("3. 客户端会自动重试最多3次")
    print("4. 重启服务器后，客户端可以恢复调用\n")
    
    try:
        # 连接到RPC服务器，添加超时控制
        print("正在连接到RPC服务器...")
        transport = create_timeout_transport(timeout=10)  # 设置10秒超时
        proxy = xmlrpc.client.ServerProxy("http://localhost:8000", transport=transport)
        print("连接成功！\n")
        
        # 测试1: 正常情况下的RPC调用
        print("-" * 60)
        print("测试1: 正常调用")
        print("-" * 60)
        
        # 使用带重试机制的函数调用远程add方法
        result = call_with_retry(proxy, 'add', 100, 200, call_timeout=3)
        print(f"调用结果: add(100, 200) = {result}\n")
        
        # 测试2: 模拟网络故障场景
        print("-" * 60)
        print("测试2: 模拟网络故障")
        print("-" * 60)
        
        print("提示: 现在可以关闭服务器进程来模拟网络故障")
        print("      (按Enter键继续，或在5秒内关闭服务器)")
        time.sleep(5)  # 给用户5秒时间关闭服务器
        
        try:
            # 尝试调用远程toUpperCase方法，模拟网络故障
            result = call_with_retry(proxy, 'toUpperCase', 'test string', max_retries=3, retry_timeout=2, call_timeout=2)
            print(f"调用结果: toUpperCase('test string') = {result}\n")
        except Exception as e:
            # 如果调用失败，提示用户可以重启服务器
            print(f"最终失败: {e}")
            print("\n提示: 现在可以重启服务器，然后按Enter键继续测试恢复功能")
            input("按Enter键继续...")  # 等待用户输入
            
            print("\n尝试恢复连接...")
            try:
                # 尝试恢复连接并调用远程方法
                result = call_with_retry(proxy, 'add', 50, 50, max_retries=3, retry_timeout=2, call_timeout=2)
                print(f"恢复成功！调用结果: add(50, 50) = {result}\n")
            except Exception as e:
                print(f"恢复失败: {e}\n")
        
        # 测试3: 超时控制测试
        print("-" * 60)
        print("测试3: 超时控制测试")
        print("-" * 60)
        print("提示: 可以在调用过程中关闭服务器来测试超时")
        print("      (按Enter键继续，或在5秒内关闭服务器)")
        time.sleep(5)  # 给用户5秒时间关闭服务器
        
        try:
            # 测试较短的重试间隔和调用超时
            result = call_with_retry(proxy, 'add', 1, 1, max_retries=2, retry_timeout=1, call_timeout=2)
            print(f"调用结果: add(1, 1) = {result}\n")
        except Exception as e:
            print(f"测试失败: {e}\n")
        
        print("=" * 60)
        print("扩展测试完成！")
        print("=" * 60)
        
    # 处理用户中断（Ctrl+C）
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    # 处理其他未预期的异常
    except Exception as e:
        print(f"\n发生错误: {e}")


# 程序入口点
if __name__ == "__main__":
    main()
