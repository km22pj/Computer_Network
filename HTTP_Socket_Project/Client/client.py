from socket import *

serverName = 'localhost' # 127.0.0.1
serverPort = 80
case_num = 1

def create_socket_and_send_message(method, path, version):
    clientSocket = socket(AF_INET, SOCK_STREAM)             # TCP기반 IPv4 client socket 생성
    clientSocket.connect((serverName, serverPort))          # server socket과 client socket을 연결

    request = method + ' ' + path + ' ' + version + '\r\n'  # request line
    header = 'Host: ' + serverName + '\r\n'                 # 요청할 서버 이름 header line
    header += 'User-Agent: Edge/143.0.3650.96\r\n'          # 요청하는 클라이언트의 정보
    header += 'Accept: text/html\r\n'                       # 요청한 데이터 형식

    # POST, PUT 메서드의 경우 body내용을 추가해줌
    if method == 'POST':
        body = 'POST메서드 데이터 추가\r\n'
    elif method == 'PUT':
        body = 'PUT메서드 파일 생성\r\n'
    else:
        body = ''

    body_len = len(body.encode('utf-8'))                        # body 바이트길이
    if body_len > 0:
        header += 'Content-Type: text/html; charset=utf-8\r\n'  # 본문 body의 데이터 타입
        header += 'Content-Length: ' + str(body_len) + '\r\n'

    header += 'Connection: close\r\n'                           # 요청이 끝나면 연결을 끊음
    header += '\r\n'

    request_message = request + header + body
    clientSocket.send(request_message.encode('utf-8'))          # client socket에 메세지 보내기

    # 응답 확인
    recieve_message = clientSocket.recv(65535)                  # 소켓 수신 버퍼에서 65535바이트를 확인하여 해독
    global case_num
    print('Request', case_num,':')
    print(request_message)
    print('Response', case_num , ':')
    print(recieve_message.decode())
    print()
    print('-----------------------------------------------')
    case_num += 1
    clientSocket.close()                                        # client socket 연결 끊기


# 6가지 Case
create_socket_and_send_message('GET', '/index.html', 'HTTP/1.1')        # 200 정상 실행
create_socket_and_send_message('HEAD', '/404.html', 'HTTP/1.1')         # 404 파일 없음
create_socket_and_send_message('PUT', '/new.html', 'HTTP/1.1')          # 201 파일 생성
create_socket_and_send_message('POST', '/index.html', 'HTTP/5.0')       # 505 버전 지원 안함
create_socket_and_send_message('GET', '/old.html', 'HTTP/1.1')          # 301 파일 이동
create_socket_and_send_message('INSERT', '/index.html', 'HTTP/1.1')     # 400 정의되지 않은 요청

