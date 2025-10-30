# coding=utf-8

import os
import platform
import tkinter
from tkinter import *
from HCNetSDK import *
from PlayCtrl import *
import ctypes

if __name__ == '__main__':
    # 加载海康SDK动态库，这里以示例路径为例
    os.chdir(r'./lib/win')
    Objdll = ctypes.CDLL(r'./HCNetSDK.dll')
    # 初始化DLL
    Objdll.NET_DVR_Init()
    
    # 用户注册设备
    DEV_IP = ctypes.create_string_buffer(b'192.168.0.2')
    DEV_PORT = 8000
    DEV_USER_NAME = ctypes.create_string_buffer(b'admin')
    DEV_PASSWORD = ctypes.create_string_buffer(b'fds147258')

    device_info = NET_DVR_DEVICEINFO_V30()
    lUserId = Objdll.NET_DVR_Login_V30(DEV_IP, DEV_PORT, DEV_USER_NAME, DEV_PASSWORD, ctypes.byref(device_info))
    if lUserId == -1:
        error_info = Objdll.NET_DVR_GetLastError()
        print("登录错误信息：" + str(error_info))
    else:
        print("登录成功，用户ID：" + str(lUserId))
    # 启用SDK写日志
    Objdll.NET_DVR_SetLogToFile(3, bytes('./SdkLog_Python/', encoding="utf-8"), False)

    # 释放资源
    Objdll.NET_DVR_Logout(lUserId)
    Objdll.NET_DVR_Cleanup()
    exit()
