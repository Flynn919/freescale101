#coding=utf-8
import cv2
import serial
import numpy as np
import numpy
import time
import json
#这段程序的主要功能是解析一个配置文件，并使用其中的配置信息来初始化一个PPNCPredictor对象。
#首先，程序调用parse_config函数来读取配置文件并将其解析为一个JSON对象。
#然后，程序尝试使用从配置文件中获取的信息来初始化一个PPNCPredictor对象。
#如果初始化过程中出现任何错误，程序将打印"init error"。
#整体来说，这段程序的目的是读取配置文件并使用其中的信息来初始化一个PPNCPredictor对象。
def parse_config(config_file):
    """parse config"""
    with open(config_file, "r") as f:
        config = json.load(f)
    return config
try:
	from ppnc import PPNCPredictor
	config = parse_config("./config.json")
	YCYC=PPNCPredictor(config)
except:
	print("init error")
#np.set_printoptions(threshold=np.inf)
cap = cv2.VideoCapture(-1)
cap.set(cv2.CAP_PROP_FOURCC,cv2.VideoWriter_fourcc('M','J','P','G'))

KUAN=320
GAO=240
cap.set(3, KUAN) # width
cap.set(4, GAO) # heightcap = cv2.VideoCapture(-1)

l = [8, 45, 65]  # [17, 55, 128]#阈值
h = [88, 255, 255]  # [24, 255, 255]#阈值



#电机0-100：反 100-200：正
class PIDController:
    def __init__(self, Kp, Ki, Kd):
        self.Kp = Kp  # 比例增益
        self.Ki = Ki  # 积分增益
        self.Kd = Kd  # 微分增益

        self.last_error = 0  # 上次的误差
        self.integral = 0  # 积分项

    def calculate(self, error):
        # 计算比例项
        proportional = self.Kp * error

        # 计算积分项
        self.integral += error
        if self.integral>3000:
            self.integral = 3000
        integral = self.Ki * self.integral
        integral = 0
        # 计算微分项
        derivative = self.Kd * (error - self.last_error)
        self.last_error = error
    	# 计算输出
        output = proportional + integral + derivative
        return output
BEILV=0
# 对图像进行高斯模糊处理
# 将图像转换为HSV颜色空间
# 定义颜色的HSV范围并创建掩码
# 对掩码进行形态学闭运算和开运算
# 使用connectedComponentsWithStats函数获取连通组件的统计信息
# 循环遍历图像的像素点以找到边缘线
# 计算边缘线的均值和误差
# 返回计算结果
def XunX(img, SX):
    cv2.imshow('frame', img)
    # Blur methods available, comment or uncomment to try different blur methods.
    #将读取到的RGB图像进行高斯滤波
    frameBGR = cv2.GaussianBlur(img, (7, 7), 0)
	#将RGB图像转换为hsv色彩模式
    hsv = cv2.cvtColor(frameBGR, cv2.COLOR_BGR2HSV)
    # HSV values to define a colour range.
	#对图像进行分割
    colorLow = numpy.array([16, 88, 46])  # [17, 55, 128]
    colorHigh = numpy.array([80, 225, 225])  # [24, 225, 225]
    mask = cv2.inRange(hsv, colorLow, colorHigh)
    # Show the first mask
    #cv2.imshow('mask-plain', mask)
    kernal = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernal)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernal)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    #for component_id in range(1, num_labels):  # 跳过背景标签0
    #    width = stats[component_id, cv2.CC_STAT_WIDTH]
    #    height = stats[component_id, cv2.CC_STAT_HEIGHT]
    #    area = stats[component_id, cv2.CC_STAT_AREA]
    #    print("Component", component_id,"Width:", width,"Height:", height,"area:", area)
        #if width > 40 and height < 120 :
        #    mask[:] = 0
    cv2.imshow('mask-plain', mask)
    # Find_Line(mask)

    # len = []#记录边线丢失
    
    SXp = np.array([])
    
    i=  DJJ_HANG -1
    #DJJ_HANG=480
    cishu=0
    left = 0
    right = DJJ_LIE
    while i >  DJJ_HANG/2:
        
        #从边上开始扫
        k=0
	SDYZ=10+5	#su du yu zhi
	if(left>10):
	  k=left-SDYZ
        while k< int(DJJ_LIE/2):
            j=int(DJJ_LIE/2)-k
            left=0
            #leftc[i]=left
            if (mask[i - 1][j] == 0) and (mask[i - 1][j - 1] == 255):
                left=j
                #leftc[i]=left
                break
            
            k=k+2
        j=int(DJJ_LIE/2)
	if right < DJJ_LIE:
		j=right-SDYZ
	#if(right<DJJ_LIE):
	#    j=right-SDYZ
        while j<DJJ_LIE:
            right=DJJ_LIE
            #rightc[i]=right
            if (mask[i - 1][j-1] == 0) and (mask[i - 1][j] == 255):
                right = j
                #rightc[i]=right
                break
            j=j+2
        
        #只有一根线的情况
        '''
        if abs(left-right)<50:
            if i>0:
                if(leftc[i]>leftc[i-1] and rightc[i]>rightc[i-1]):
                    #这里可能会反
                    right=DJJ_LIE
                if(leftc[i]<leftc[i-1] and rightc[i]<rightc[i-1]):
                    #这里可能会反
                    left=0
        '''
        
        medim[cishu]=int((left+right)/2)
	BEILV=10
        i=i - BEILV
	cishu = cishu +  1
    myerror = 0
    
    #for i in range(len(medim)):
    for i in range(cishu):
        point=(int(medim[i]),(GAO-i*BEILV))
        #那个图是从上到下的所以翻一下
        
        #myerror = myerror + int(DJJ_LIE/2) -int(medim[len(medim)-i-1])
        myerror = myerror + int(DJJ_LIE/2)- int(medim[i])
	#myerror = myerror - int(medim[i])
	#print(medim[i])
        cv2.circle(mask, point, 3, (255, 0, 0),2)
    cv2.imshow('mask2', mask)
    cv2.waitKey(1)
    #print(myerror)
    #myerror = myerror -int(DJJ_LIE/2)*cishu
    myerror = (myerror )/cishu
    #myerror = myerror *200
    print(myerror,"mid:",int(DJJ_LIE/2)*cishu)
    return SX, myerror, SXp

lastSubDistance = 0
ImageCount = 0
lasterror = 0
DistanceTable = []
lasterror3 = 0
lasterror2 = 0
pid_controller = PIDController(Kp=0.82, Ki=0, Kd=0.2)
ck = serial.Serial('/dev/ttyS1', 115200)
def phsf(data):
	ph=[]
	for i in range(len(data)):
		if i<3:
			ph.append(sum(data[:i+1])/(i+1))
		else:
			ph.append(sum(data[i-3:i+1])/(i+1))
	return ph
while cap.isOpened():
	try:
	    	retval, img = cap.read()
	    	#height, width, _ = img.shape
		height = GAO
		width = KUAN
	 	#宽度
		new_width = KUAN
		#高度
		new_height = GAO
		#img = cv2.resize(img,(160,))
		DJJ_HANG=new_height
		DJJ_LIE=new_width
		medim = np.zeros(DJJ_HANG)
		leftc = np.zeros(DJJ_HANG)
		rightc = np.zeros(DJJ_HANG)

		start_x = (width - new_width) // 2
		end_x = start_x + new_width
		start_y = (height - new_height) // 2
		end_y = start_y + new_height
		cropped_frame = img[start_y:end_y, start_x:end_x]
		
		mm, myerror, SXp = XunX(cropped_frame, 1)
		#myerror=0
		if myerror>200:
		    myerror=200
		if myerror<-200:
		    myerror=-200



		control_output = pid_controller.calculate(myerror)
		print("pid err_control:",control_output)
		myerror = int(control_output)
		BASE_SPEED=45+100
		if myerror < 2 and myerror > -2:
		    BASE_SPEED = BASE_SPEED + 0
		zuo_qian = BASE_SPEED - myerror
		zuo_hou = BASE_SPEED - myerror
		you_qian = BASE_SPEED + myerror
		you_hou = BASE_SPEED + myerror
	    	cv2.imshow("Image" ,img)

		ck.write('a')
		time.sleep(0.001)
		ck.write('b')
		time.sleep(0.001)
		ck.write(chr(zuo_qian))
		#ck.write('1')
		time.sleep(0.001)
		ck.write(chr(zuo_hou))
		#ck.write('1')
		time.sleep(0.001)
		ck.write(chr(you_hou))
		time.sleep(0.001)
		ck.write(chr(you_qian))
		#ck.write('1')
		#ck.write('1')
		time.sleep(0.001)
		ck.write('1')
		time.sleep(0.001)
		ck.write('c')
		time.sleep(0.001)
		ck.write('d')
		time.sleep(0.001)


	    	if cv2.waitKey(1) == 27:
			break;
	except:
		cap.release()
		cv2.destroyAllWindows()
	    	if cv2.waitKey(1) == 27:

			
			break;
		print("img error")
cap.release()
cv2.destroyAllWindows()
