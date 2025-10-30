# coding=utf-8

import os
import platform
import time
import ctypes
import tkinter
from tkinter import *

from HCNetSDK import *
from module.Playback import OpenPlayback, playBackInitial, CleanPlayBackUp
from module import GetPlayBackFile
from module.Preview import OpenPreview, RealDataCallBack_V30, InitializeGlobals, CleanRealUp

# 登录的设备信息
DEV_IP = ctypes.create_string_buffer(b'192.168.0.2')
DEV_PORT = 8000
DEV_USER_NAME = ctypes.create_string_buffer(b'admin')
DEV_PASSWORD = ctypes.create_string_buffer(b'fds147258')

PlayCtrl_Port = ctypes.c_long(-1)  # 播放句柄
WINDOWS_FLAG = True


def SetSDKInitCfg(Objdll, strPath, WINDOWS_FLAG):
    sdk_ComPath = NET_DVR_LOCAL_SDK_PATH()
    sdk_ComPath.sPath = strPath
    Objdll.NET_DVR_SetSDKInitCfg(2, ctypes.byref(sdk_ComPath))

    if WINDOWS_FLAG:
        Objdll.NET_DVR_SetSDKInitCfg(3, ctypes.create_string_buffer(strPath + b'\\libcrypto-1_1-x64.dll'))
        Objdll.NET_DVR_SetSDKInitCfg(4, ctypes.create_string_buffer(strPath + b'\\libssl-1_1-x64.dll'))
    else:
        Objdll.NET_DVR_SetSDKInitCfg(3, ctypes.create_string_buffer(strPath + b'/libcrypto.so.1.1'))
        Objdll.NET_DVR_SetSDKInitCfg(4, ctypes.create_string_buffer(strPath + b'/libssl.so.1.1'))


def LoginDev(Objdll, DEV_IP, DEV_PORT, DEV_USER_NAME, DEV_PASSWORD):
    # 登录注册设备
    device_info = NET_DVR_DEVICEINFO_V30()
    lUserId = Objdll.NET_DVR_Login_V30(DEV_IP, DEV_PORT, DEV_USER_NAME, DEV_PASSWORD, ctypes.byref(device_info))
    return (lUserId, device_info)


def Initialize(Objdll, Playctrldll):
    # 初始化DLL
    Objdll.NET_DVR_Init()
    Objdll.NET_DVR_SetLogToFile(3, bytes('./SdkLog_Python/', encoding="utf-8"), False)

    # 获取一个播放句柄
    if not Playctrldll.PlayM4_GetPort(ctypes.byref(PlayCtrl_Port)):
        print(u'获取播放库句柄失败')


def GetPlatform():
    sysstr = platform.system()
    if sysstr != "Windows":
        global WINDOWS_FLAG
        WINDOWS_FLAG = False


# 获取IP接入配置参数
def get_ip_channel_info(user_id):
    ibr_bytes_returned = c_int(0)  # 获取返回字节数
    m_str_ippara_cfg = NET_DVR_IPPARACFG_V40()
    memset(byref(m_str_ippara_cfg), 0, sizeof(m_str_ippara_cfg))  # 清空结构体

    # lpIpParaConfig 接收数据的缓冲指针
    lp_ip_para_config = cast(pointer(m_str_ippara_cfg), POINTER(NET_DVR_IPPARACFG_V40))

    # 假设你已经定义了 hCNetSDK 和相应的方法
    b_ret = Objdll.NET_DVR_GetDVRConfig(user_id, NET_DVR_GET_IPPARACFG_V40, 0, lp_ip_para_config,
                                        sizeof(m_str_ippara_cfg), byref(ibr_bytes_returned))

    if b_ret:
        print("起始数字通道号：", m_str_ippara_cfg.dwStartDChan)

        for i_channel_num in range(m_str_ippara_cfg.dwDChanNum):
            channel_num = i_channel_num + m_str_ippara_cfg.dwStartDChan
            stream_mode = m_str_ippara_cfg.struStreamMode[i_channel_num]

            if stream_mode.uGetStream.struChanInfo.byEnable == 1:
                print("IP通道", channel_num, "在线")
            else:
                print("IP通道", channel_num, "不在线")
    else:
        print("获取通道信息失败, 错误码: %d" % Objdll.NET_DVR_GetLastError())




if __name__ == '__main__':
    if WINDOWS_FLAG:
        os.chdir(r'./lib/win')
        Objdll = ctypes.CDLL(r'./HCNetSDK.dll')
        Playctrldll = ctypes.CDLL(r'./PlayCtrl.dll')
    else:
        os.chdir(r'./lib/linux')
        Objdll = ctypes.cdll.LoadLibrary(r'./libhcnetsdk.so')
        Playctrldll = ctypes.cdll.LoadLibrary(r'./libPlayCtrl.so')

    SetSDKInitCfg(Objdll, os.getcwd().encode('gbk') if WINDOWS_FLAG else os.getcwd().encode('utf-8'), WINDOWS_FLAG)

    Initialize(Objdll, Playctrldll)
    net_dvr_local_general_cfg = NET_DVR_LOCAL_GENERAL_CFG()
    net_dvr_local_general_cfg.byNotSplitRecordFile = 1
    Objdll.NET_DVR_SetSDKLocalCfg(17, byref(net_dvr_local_general_cfg))

    (lUserId, device_info) = LoginDev(Objdll, DEV_IP, DEV_PORT, DEV_USER_NAME, DEV_PASSWORD)
    if lUserId < 0:
        print('Login device fail, error code is: %d' % Objdll.NET_DVR_GetLastError())
        Objdll.NET_DVR_Cleanup()
        exit()
    else:
        print("NET_DVR_Login_V30登录成功！！！")

    # 打开预览
    print("预览窗口调用示例、播放库回调抓图")
    # 初始化预览全局变量
    # InitializeGlobals(Objdll, Playctrldll, cv, PlayCtrl_Port, win)  # 带窗口
    InitializeGlobals(Objdll, Playctrldll, PlayCtrl_Port)     # 不带窗口
    global funcRealDataCallBack_V30
    funcRealDataCallBack_V30 = REALDATACALLBACK(RealDataCallBack_V30)
    lRealPlayHandle = OpenPreview(lUserId, funcRealDataCallBack_V30)
    if lRealPlayHandle < 0:
        print('开始预览失败, 错误码: %d' % Objdll.NET_DVR_GetLastError())
        Objdll.NET_DVR_Logout(lUserId)
        Objdll.NET_DVR_Cleanup()
        exit()
    else:
        print("NET_DVR_RealPlay_V40接口调用成功！！！")
    STREAM_3GPP = 0x2    # 3GPP 文件层（用于存储）
    timestamp = time.strftime("%Y%m%d_%H%M%S", time.localtime())
    out_filename = "%s.mp4" % timestamp
    out_path = os.path.abspath(os.path.join('./resource/video', out_filename))

    if not os.path.exists(os.path.dirname(out_path)):
        print("目录不存在，创建目录：", os.path.dirname(out_path))
        os.makedirs(os.path.dirname(out_path))
    # Windows 下 SDK 常用 GBK 编码文件名；Linux 下用 utf-8
    enc = 'gbk' if WINDOWS_FLAG else 'utf-8'
    out_path_buf = ctypes.create_string_buffer(out_path.encode(enc))

    b_ret = Objdll.NET_DVR_SaveRealData_V30(lRealPlayHandle, ctypes.c_uint(STREAM_3GPP), out_path_buf)
    if not b_ret:
        print('NET_DVR_SaveRealData_V30 启动录像失败，错误码: %d' % Objdll.NET_DVR_GetLastError())
    else:
        print('正在保存到:', out_path)

    # 等待 10 秒模拟录像（对应 C++ Sleep(10000)）
    time.sleep(10)
    # SaveRealData = Objdll.NET_DVR_SaveRealData_V30(lRealPlayHandle, 
    #                                                STREAM_3GPP, './resource/video/preview_video.mp4')
    """
    释放sdk资源
    """
    Objdll.NET_DVR_Logout(lUserId)
    Objdll.NET_DVR_Cleanup()
