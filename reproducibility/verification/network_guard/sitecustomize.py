"""Test-only hook: fail any outbound Python socket connection."""
import socket,os
def blocked(*args,**kwargs):
    with open(os.environ['A4_NETWORK_LOG'],'a') as stream:stream.write('Python connection attempted\n')
    raise RuntimeError('Reproduction test forbids network connections')
socket.socket.connect=blocked
socket.socket.connect_ex=blocked
socket.create_connection=blocked
