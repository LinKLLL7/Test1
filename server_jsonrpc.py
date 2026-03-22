# 导入标准库模块
import json
import http.server
import socketserver
from urllib.parse import parse_qs


# 定义要暴露为RPC服务的函数：加法运算
def add(a, b):
    """
    远程加法函数
    
    Args:
        a: 第一个加数
        b: 第二个加数
    
    Returns:
        a和b的和
    """
    return a + b


# 定义要暴露为RPC服务的函数：字符串转大写
def toUpperCase(s):
    """
    远程字符串大写转换函数
    
    Args:
        s: 要转换的字符串
    
    Returns:
        转换为大写后的字符串
    """
    return s.upper()


# 定义可用的远程方法
METHODS = {
    'add': add,
    'toUpperCase': toUpperCase
}


# 自定义JSON-RPC请求处理器
class JSONRPCHandler(http.server.BaseHTTPRequestHandler):
    """
    JSON-RPC请求处理器类
    继承自BaseHTTPRequestHandler，处理HTTP请求并返回JSON-RPC响应
    """
    
    def do_POST(self):
        """
        处理POST请求
        JSON-RPC请求通常通过HTTP POST方法发送
        """
        # 读取请求体内容
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            # 解析JSON请求
            request = json.loads(post_data.decode('utf-8'))
            
            # 提取请求信息
            method_name = request.get('method')
            params = request.get('params', [])
            request_id = request.get('id')
            
            # 查找并调用对应的方法
            if method_name in METHODS:
                try:
                    # 调用本地函数
                    result = METHODS[method_name](*params)
                    
                    # 构建成功响应
                    response = {
                        'jsonrpc': '2.0',
                        'result': result,
                        'id': request_id
                    }
                    status_code = 200
                    
                except Exception as e:
                    # 构建错误响应
                    response = {
                        'jsonrpc': '2.0',
                        'error': {
                            'code': -32603,
                            'message': f'Internal error: {str(e)}'
                        },
                        'id': request_id
                    }
                    status_code = 500
            else:
                # 方法不存在
                response = {
                    'jsonrpc': '2.0',
                    'error': {
                        'code': -32601,
                        'message': 'Method not found'
                    },
                    'id': request_id
                }
                status_code = 404
            
            # 发送响应
            self.send_response(status_code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        except json.JSONDecodeError:
            # JSON解析错误
            response = {
                'jsonrpc': '2.0',
                'error': {
                    'code': -32700,
                    'message': 'Parse error'
                },
                'id': None
            }
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def log_message(self, format, *args):
        """重写日志方法，减少输出"""
        pass


# 主函数，创建并启动JSON-RPC服务器
def main():
    # 创建HTTP服务器实例
    # 参数1: 服务器地址和端口 ('localhost', 8001)
    # 参数2: 请求处理器类
    # 注意：使用8001端口，避免与XML-RPC服务器的8000端口冲突
    PORT = 8001
    HOST = 'localhost'
    
    with socketserver.TCPServer((HOST, PORT), JSONRPCHandler) as server:
        # 打印服务器启动信息
        print(f"JSON-RPC Server is running on http://{HOST}:{PORT}")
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