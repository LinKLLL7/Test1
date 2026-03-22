# 简单测试
print("开始测试...")

try:
    import json
    print("json模块导入成功")
    
    import http.server
    print("http.server模块导入成功")
    
    import socketserver
    print("socketserver模块导入成功")
    
    # 测试JSON序列化
    test_data = {"jsonrpc": "2.0", "method": "add", "params": [10, 20], "id": 1}
    json_str = json.dumps(test_data)
    print(f"JSON序列化测试成功: {json_str}")
    
    # 测试JSON反序列化
    parsed = json.loads(json_str)
    print(f"JSON反序列化测试成功: {parsed}")
    
    print("\n所有测试通过！")
    
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()