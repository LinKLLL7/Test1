from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.server import SimpleXMLRPCRequestHandler


class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ('/RPC2',)


def add(a, b):
    return a + b


def toUpperCase(s):
    return s.upper()


def main():
    server = SimpleXMLRPCServer(('localhost', 8000), requestHandler=RequestHandler)
    server.register_introspection_functions()
    
    server.register_function(add, 'add')
    server.register_function(toUpperCase, 'toUpperCase')
    
    print("RPC Server is running on http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer is shutting down...")


if __name__ == "__main__":
    main()
