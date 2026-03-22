# 简单的测试文件
import json
import http.server
import socketserver

print("测试JSON-RPC服务器代码...")

# 定义要暴露的函数
def add(a, b):
    return a + b

def toUpperCase(s):
    return s.upper()

# 定义可用的远程方法
METHODS = {
    'add': add,
    'toUpperCase': toUpperCase
}

# 自定义JSON-RPC请求处理器
class JSONRPCHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            request = json.loads(post_data.decode('utf-8'))
            method_name = request.get('method')
            params = request.get('params', [])
            request_id = request.get('id')
            
            if method_name in METHODS:
                result = METHODS[method_name](*params)
                response = {
                    'jsonrpc': '2.0',
                    'result': result,
                    'id': request_id
                }
                status_code = 200
            else:
                response = {
                    'jsonrpc': '2.0',
                    'error': {
                        'code': -32601,
                        'message': 'Method not found'
                    },
                    'id': request_id
                }
                status_code = 404
            
            self.send_response(status_code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        except json.JSONDecodeError:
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
        pass

if __name__ == "__main__":
    print("启动JSON-RPC服务器...")
    PORT = 8001
    HOST = 'localhost'
    
    try:
        with socketserver.TCPServer((HOST, PORT), JSONRPCHandler) as server:
            print(f"JSON-RPC Server is running on http://{HOST}:{PORT}")
            print("按Ctrl+C停止服务器")
            server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"启动服务器时出错: {e}")