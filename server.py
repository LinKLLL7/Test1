# 导入XML-RPC服务器模块
from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.server import SimpleXMLRPCRequestHandler


# 定义请求处理器类，继承自SimpleXMLRPCRequestHandler
# 用于处理客户端的RPC请求
class RequestHandler(SimpleXMLRPCRequestHandler):
    # 限定RPC请求路径，只有/RPC2路径的请求会被处理
    # 提高服务器安全性，避免所有路径都接受RPC请求
    rpc_paths = ('/RPC2',)


# 定义要暴露为RPC服务的函数：加法运算
def add(a, b):
    return a + b


# 定义要暴露为RPC服务的函数：字符串转大写
def toUpperCase(s):
    return s.upper()


# 主函数，创建并启动RPC服务器
def main():
    # 创建RPC服务器实例
    # 参数1: 服务器地址和端口 ('localhost', 8000)
    # 参数2: 请求处理器类
    server = SimpleXMLRPCServer(('localhost', 8000), requestHandler=RequestHandler)
    
    # 注册自省函数，允许客户端查询服务器提供的方法
    # 例如客户端可以调用system.listMethods()获取所有可用方法
    server.register_introspection_functions()
    
    # 注册远程方法
    # 参数1: 本地函数对象
    # 参数2: 客户端调用时使用的方法名
    server.register_function(add, 'add')
    server.register_function(toUpperCase, 'toUpperCase')
    
    # 打印服务器启动信息
    print("RPC Server is running on http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    
    try:
        # 启动服务器，进入无限循环等待客户端请求
        server.serve_forever()
    except KeyboardInterrupt:
        # 捕获Ctrl+C中断信号，优雅关闭服务器
        print("\nServer is shutting down...")


# 程序入口点
if __name__ == "__main__":
    main()
