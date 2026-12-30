# server .py

import socket
port=60000
s =socket.socket()
host=socket.gethostname()
s.bind((host,port))
s.listen(15)
print('Server listening....')
while True :
    conn,addr=s.accept()
    print ('Got connection from',addr)
    data=conn.recv(1024)
    print ('Server received',repr(data.decode()))
    filename='mytext.txt'
    with open(filename,'rb') as f:
        l =f.read(1024)
        while (l):
            conn.sendall(l)
            print ('Sent',repr(l))
            l =f.read(1024)
    # Only after the whole file has been sent
    print ('Done sending')
    conn.sendall('->Thank you for connecting'.encode())
    conn.close()
