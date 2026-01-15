from socket import *
from datetime import datetime
import os

serverPort = 80
serverSocket = socket(AF_INET, SOCK_STREAM) # TCP기반 IPv4 server socket 생성
serverSocket.bind(('', serverPort))         # Server socket에 포트번호 붙이기

# 서버 요청 받기 시작
serverSocket.listen()
print("The server is running")


while True:
    connectionSocket, addr = serverSocket.accept()                  # 요청오면 connection 생성

    try:
        # 수신
        message = connectionSocket.recv(65535).decode()             # 소켓 수신 버퍼에서 65535바이트를 확인하여 해독
        request = message.split('\r\n\r\n', 1)                      # header와 doby 분리
        header_part = request[0]
        body_part = request[1] if len(request) > 1 else ''          # request길이가 1이면 body는 공백으로 설정

        # request line
        header_line = header_part.split('\r\n')                     # 줄마다 분리
        headers = header_line[0].split()                            # 맨 첫번째 줄 request line 분리
        method = headers[0]
        path = headers[1]
        version = headers[2]

        root = os.path.dirname(os.path.abspath(__file__))
        filename = root + path                                       # 파일 경로 설정

        update_path = {'/old.html': '/new.html'}                     # 경로가 변경된 파일들

        # 헤더 설정
        now = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')   # 형식에 맞게 현재 날짜를 설정
        header = 'Date: ' + now + '\r\n'
        header += 'Server: PythonServer/3.10\r\n'                       # 서버 이름 설정


        # POST-응답 505
        if version != 'HTTP/1.1':                                       # 첫번째, 버전이 HTTP/1.1이 아닌 경우
            status = 'HTTP/1.1 505 Version Not Supported\r\n'
            body = '지원하지 않는 HTTP 버전입니다.'

        # GET-응답 301
        elif path in update_path:                                       # 두번째, 변경된 경로를 찾을 경우
            status = 'HTTP/1.1 301 Moved Permanently\r\n'
            header += 'Location: ' + update_path[path] + '\r\n'
            body = '요청된 경로 /old.html는 /new.html로 이동되었습니다'

        else:                                                           # 세번째, 메서드 구분
            # GET-응답 200
            if method == 'GET':                                             # 1. 파일 읽기 GET 메서드
                try:
                    with open(filename, 'rb') as f:
                        body = f.read().decode('utf-8')                     # body에 파일 내용을 저장
                    status = 'HTTP/1.1 200 OK\r\n'                          # 파일 가져오기 성공 200
                except FileNotFoundError:                                   # 파일이 없다면 404
                    status = 'HTTP/1.1 404 Not Found\r\n'
                    body = "파일을 찾을 수 없습니다."

            # HEAD-응답 404
            elif method == 'HEAD':                                          # 2. 파일 확인 후 헤더만 전달 HEAD 메서드
                if os.path.exists(filename):
                    status = 'HTTP/1.1 200 OK\r\n'                          # 파일이 존재하면 200
                else:
                    status = 'HTTP/1.1 404 Not Found\r\n'                   # 파일이 없다면 404
                body = ""                                                   # HEAD메서드는 body를 비워 둠

            # PUT-응답 201
            elif method == 'PUT':                                           # 3. 파일 쓰기 PUT 메서드
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(body_part)                                      # 요청된 body내용 저장
                status = 'HTTP/1.1 201 Created\r\n'
                body = path + ' 파일이 생성 되었습니다.'

            # POST-응답 200
            elif method == 'POST':                                          # 4. 파일 추가 POST 메서드
                with open(filename, 'a', encoding='utf-8') as f:
                    f.write(body_part)
                status = 'HTTP/1.1 200 OK\r\n'
                body = path +'파일에 데이터가 추가되었습니다.'

            # INSERT-응답 400
            else:                                                           # 그 외 정의되지 않은 메서드
                status = 'HTTP/1.1 400 Bad Request\r\n'
                header += 'Allow: GET, PUT, HEAD, POST\r\n'
                body = '요청 형식이 잘못되었습니다.'


        if body:                                                        # body의 길이
            header += 'Content-Type: text/html; charset=utf-8\r\n'      # 본문 body의 데이터 타입
            header += 'Content-Length: ' + str(len(body.encode('utf-8'))) + '\r\n'
        else:
            header += 'Content-Length: 0\r\n'
        header += 'Connection: close\r\n'
        header += '\r\n'
        response = status + header + body                               # 응답 메세지 생성
        connectionSocket.send(response.encode('utf-8'))                 # 연결된 소켓으로 전달

    # 예외 발생했을때 처리
    except Exception as e:
        print('Server Error :', e)

    connectionSocket.close()        # 소켓 연결 종료