# -*- coding: utf-8 -*-
import os
import time
from ctypes import cast
import ctypes
from HCNetSDK import *

if __name__ == '__main__':
# 登录的设备信息
    DEV_IP = ctypes.create_string_buffer(b'192.168.0.2')
    DEV_PORT = 8000
    DEV_USER_NAME = ctypes.create_string_buffer(b'admin')
    DEV_PASSWORD = ctypes.create_string_buffer(b'fds147258')