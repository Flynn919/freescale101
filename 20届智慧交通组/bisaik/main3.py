import cv2
import time
import socket
import threading
import sys
import os
import serial
import json
from procecss_camera import procecss_camera
# UDP通信配置
from Yesense_Decode import YesenseDecoder
decoder = YesenseDecoder()
imu = decoder.open_serial('/dev/ttyACM0', 460800)
UDP_ADDR = ('127.0.0.1', 9998)  # 使用同一个端口接收两类消息
CONTROL_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# 全局变量
latest_control_message = None
latest_flag_message = None
empty_flag=True
# 创建线程锁
control_message_lock = threading.Lock()
flag_message_lock = threading.Lock()
time.sleep(0.1)
#
ck = serial.Serial("/dev/ttyTHS0", 115200, timeout=0.001)
ck.baudrate=115200
ck.bytesize=serial.EIGHTBITS
ck.parity=serial.PARITY_NONE
ck.stopbits=serial.STOPBITS_ONE
time.sleep(0.1)
DETECTION_PORT = 5005            # 目标检测结果接收端口
DETECTION_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

latest_detections = None
detection_lock = threading.Lock()
def parse_control_string(s: str) -> dict:
    """解析控制字符串（格式：@A400B100C300D200&%）"""
    try:
        # 检查字符串格式
        if not (s.startswith('@A') and 'B' in s and 'C' in s and 'D' in s and s.endswith('&%')):
            return None 
        # 去除首尾标记
        content = s[2:-2]
        # 提取A值（从开头到B）
        a_end = content.index('B')
        a_value = int(content[:a_end])
        # 提取B值（从B到C）
        b_start = a_end + 1
        b_end = content.index('C', b_start)
        b_value = int(content[b_start:b_end])
        # 提取C值（从C到D）
        c_start = b_end + 1
        c_end = content.index('D', c_start)
        c_value = int(content[c_start:c_end])
        # 提取D值（D之后全部）
        d_value = int(content[c_end + 1:])
        return {
            'A': a_value,
            'B': b_value,
            'C': c_value,
            'D': d_value
        }
    except (ValueError, IndexError) as e:
        print(f"控制消息解析失败: {e}")
        return None
def parse_flag_string(s: str) -> int:
    """解析标志字符串（格式：@F0&%）"""
    try:
        if not (s.startswith('@F') and s.endswith('&%')):
            return None    
        # 提取F后面的数字
        flag = int(s[2:-2])
        return flag
    except (ValueError, IndexError) as e:
        print(f"标志消息解析失败: {e}")
        return None
def update_control_message(new_message):
    """安全更新控制消息"""
    global latest_control_message
    with control_message_lock:
        latest_control_message = new_message
        #print(f"更新控制消息: {new_message}")
def get_control_message():
    """安全获取控制消息"""
    global latest_control_message
    with control_message_lock:
        return latest_control_message
def update_flag_message(new_message):
    """安全更新标志消息"""
    global latest_flag_message
    with flag_message_lock:
        latest_flag_message = new_message
        #print(f"更新标志消息: {new_message}")
def get_flag_message():
    """安全获取标志消息"""
    global latest_flag_message
    with flag_message_lock:
        return latest_flag_message
def message_receive_thread():
    """消息接收线程"""
    print("消息接收线程启动")
    CONTROL_SOCKET.bind(UDP_ADDR)
    while True:
        try:
            data, addr = CONTROL_SOCKET.recvfrom(1024)
            message = data.decode('utf-8').strip()
            #print(f"收到原始消息: {message}")
            
            # 根据消息类型处理
            if message.startswith('@A') and message.endswith('&%'):
                update_control_message(message)
                parsed = parse_control_string(message)
                #if parsed:
                    #print(f"解析后的控制消息: {parsed}")
                    
            elif message.startswith('@F') and message.endswith('&%'):
                update_flag_message(message)
                flag = parse_flag_string(message)
                #if flag is not None:
                    #print(f"解析后的标志消息: {flag}")
        except Exception as e:
            print(f"接收消息时出错: {e}")
def restore_control_message(parsed_dict: dict) -> str:
    try:
        # 检查字典是否包含必要的键
        required_keys = ['A', 'B', 'C', 'D']
        if not all(key in parsed_dict for key in required_keys):
            raise ValueError("字典缺少必要的键(A,B,C,D)")
        # 获取各参数值
        a = int(parsed_dict['A'])
        b = int(parsed_dict['B'])
        c = int(parsed_dict['C'])
        d = int(parsed_dict['D'])
        # 构建消息字符串
        restored_msg = f"@A{a}B{b}C{c}D{d}&%"
        return restored_msg
    except (ValueError, TypeError) as e:
        print(f"还原控制消息时出错: {e}")
        return None
script_path = "/home/jetson/Desktop/bisai/Laneprocess.py"
def run_script():
    os.system(f"{sys.executable} {script_path}")
detect_path = "/home/jetson/Desktop/bisai/detect.py"
def detect_script():
    os.system(f"{sys.executable} {detect_path}")
def update_detections(new_detections):
    """安全更新检测结果"""
    global latest_detections
    with detection_lock:
        latest_detections = new_detections
def get_detections():
    """安全获取检测结果"""
    global latest_detections
    with detection_lock:
        return latest_detections
def detection_receive_thread():
    """目标检测结果接收线程"""
    print("目标检测接收线程启动")
    DETECTION_SOCKET.bind(('127.0.0.1', DETECTION_PORT))
    while True:
        try:
            data, _ = DETECTION_SOCKET.recvfrom(4096)
            detections = json.loads(data.decode('utf-8'))
            update_detections(detections)  
        except json.JSONDecodeError:
            print("检测结果JSON解析失败")
        except Exception as e:
            print(f"检测结果接收错误: {e}")
def testimu():
        while True:
                time.sleep(0.1)
                # 确保读取足够的数据（例如至少 10 字节）
                imu_data = imu.read(imu.in_waiting or 1) # 或根据协议调整长度
                if imu_data:
                    result = decoder.decode_data(imu_data, len(imu_data))
                    z_data = round(result['yaw'], 2)
                    print("z_data:", z_data)
                time.sleep(0.1)            
'''
//左路牌标志	          L
//右路牌标志	          R

//环前距离积分清零标志		   V

//出环航向角标志			F
//入环航向角标志			E
//投射一区路程积分清零标志	     H
//投射一区航向角标志		  T
//食材区标志			  M
//投射二区航向角标志		  G
//bmi任务区标志             U
//帮扶老人任务标志	         O




'''     
#入环距离z_data=136 +-10
#入环转弯z_data=53 +-10
#出环转弯z_data=-165 +-10
key_model=1
time_flag=0
open_flag=0
time.sleep(0.1)
def main():
    global key_model
    global time_flag
    global open_flag
    exit_event = threading.Event()
    threads = [
        threading.Thread(target=message_receive_thread, daemon=True),
        threading.Thread(target=run_script, daemon=True),
        threading.Thread(target=detect_script, daemon=True),
        threading.Thread(target=detection_receive_thread, daemon=True)
    ]
    for t in threads:
        t.start()
    try:
        while True:
            
            try:
                z_data=9999
                # 确保读取足够的数据（例如至少 10 字节）
                time.sleep(0.05)
                imu_data = imu.read(imu.in_waiting or 1) # 或根据协议调整长度
                if imu_data:
                    result = decoder.decode_data(imu_data, len(imu_data))
                    if result !=None:
                       z_data = round(result['yaw'], 2)
                    else:
                        print("zxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
                    #print("z",z_data)
                time.sleep(0.01)

                if key_model==2 and (z_data>20 and z_data<55):
                    for i in range(0,5,1):
                        ck.write("E".encode())
                        print("入环航向角标志发送")
                if  key_model==2 and (z_data>-150 and z_data<-130):
                    for i in range(0,5,1):
                        ck.write("F".encode())
                        print("出环航向角标志发送")
                if key_model==2 and(z_data>80 and z_data<100):
                    for i in range(0,5,1):
                        ck.write("H".encode())
                        print("投射一区路程积分清零标志发送")
                if key_model==2 and (z_data>164 and z_data<180) or (z_data<-164 and z_data>-178):
                    for i in range(0,5,1):
                        ck.write("T".encode())
                        print("投射一区航向角标志")
                if  key_model==2 and (z_data<-80 and z_data>-100):    
                    for i in range(0,5,1):
                        ck.write("G".encode())
                        print("投射二区航向角标志发送")


                        
                detection_result=get_detections()
                if detection_result=={'detections': []} or detection_result==None:
                    detection ="None"
                    class_name ="None"
                    confidence = "None"
                    center_x = "None"
                    center_y = "None"
                    empty_flag=True
                else:
                    empty_flag=False
                    detection = detection_result['detections'][0]
                    class_name = detection['class']
                    confidence = detection['confidence']
                    center_x = detection['center_x']
                    center_y = detection['center_y']
                    print("class_name,confidence,center_x,center_y",class_name,confidence,center_x,center_y)
                control_msg = get_control_message()
                flag_msg = get_flag_message()
                if control_msg==None:
                    control_msg="@A0B0C0D0&%\n"
                    ck.write(control_msg.encode())
                if flag_msg==None:
                    flag_msg=1
                detection_result=get_detections()
                if detection_result=={'detections': []} or detection_result==None:
                    detection ="None"
                    class_name ="None"
                    confidence = "None"
                    center_x = "None"
                    center_y = "None"
                    empty_flag=True
                else:
                    empty_flag=False
                    detection = detection_result['detections'][0]
                    class_name = detection['class']
                    confidence = detection['confidence']
                    center_x = detection['center_x']
                    center_y = detection['center_y']
                    print("class_name,confidence,center_x,center_y",class_name,center_x,center_y)  
                if detection =="None" or key_model==2:
                    if flag_msg == "@F0&%":
                        if control_msg and isinstance(control_msg, str) and control_msg.startswith('@A') and control_msg.endswith('&%'):
                            speed_control = control_msg + "\n"  # 添加换行符
                            try:
                                ck.write(speed_control.encode())
                                #print(speed_control)
                                time.sleep(0.01)
                                #print(speed_control)
                            except serial.SerialException as e:
                                print(f"串口发送失败: {e}")
                                speed_control="@A0B0C0D0&%\n"
                                ck.write(speed_control.encode())
                                time.sleep(0.01)
                                continue
                    elif flag_msg == "@F1&%":
                        flag_msg="@F0&%"
                        speed_control = "@A0B0C0D0&%\n"
                        for i in range(0,10,1):
                            ck.write(speed_control.encode())
                        #time.sleep(1)
                        flag=procecss_camera()
                        #time.sleep(1)
                        #flag=1
                        print("转弯",flag)
                        if flag == 1:#1代表左转
                            for i in range(0,10,1):
                                muban_control = "L\n"
                                ck.write(muban_control.encode())
                                print("左转发送ok")
                        elif flag == 2:#2代表右转
                            for i in range(0,10,1):
                                muban_control = "R\n"
                                ck.write(muban_control.encode())
                                print("右转发送ok")
                elif class_name=="kuangjia" and key_model==1:     
                    for i in range(0,8,1):  
                        ck.write("U".encode())
                        ck.write("V".encode())
                        print("U ,V已发送")
                    key_model=2
            except Exception as e:
                import traceback
                speed_control = "@A0B0C0D0&%\n"
                ck.write(speed_control.encode())
                traceback.print_exc()  # 显示完整错误堆栈（含行号）
                continue
    except KeyboardInterrupt:
        print("检测到Ctrl+C,准备退出...")
    finally:
        # 统一清理资源
        print("正在释放资源...")
        exit_event.set()
        speed_control = "@A0B0C0D0&%\n"
        ck.write(speed_control.encode())
        for t in threads:
            t.join(timeout=2.0)  # 等待线程结束（最多1秒）
        #imu.close()
        ck.close()
        print("所有资源已释放，程序退出。")
    # 检查退出条件
if __name__ == "__main__": 
    main()

