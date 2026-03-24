#coding=utf-8
import cv2
import serial
import numpy as np
import numpy
import time

#np.set_printoptions(threshold=np.inf)
cap = cv2.VideoCapture(-1)
cap.set(cv2.CAP_PROP_FOURCC,cv2.VideoWriter_fourcc('M','J','P','G'))
cap.set(3, 320) # width
cap.set(4, 240) # heightcap = cv2.VideoCapture(-1)

l = [16, 45, 65]  # [17, 55, 128]#阈值
h = [44, 255, 255]  # [24, 255, 255]#阈值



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

def XunX(img, SX):
    cv2.imshow('frame', img)
    # Blur methods available, comment or uncomment to try different blur methods.
    frameBGR = cv2.GaussianBlur(img, (7, 7), 0)

    hsv = cv2.cvtColor(frameBGR, cv2.COLOR_BGR2HSV)
    # HSV values to define a colour range.

    colorLow = numpy.array([33, 43, 46])  # [17, 55, 128]
    colorHigh = numpy.array([80, 225, 225])  # [24, 225, 225]
    mask = cv2.inRange(hsv, colorLow, colorHigh)
    # Show the first mask
    #cv2.imshow('mask-plain', mask)
    kernal = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernal)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernal)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for component_id in range(1, num_labels):  # 跳过背景标签0
        width = stats[component_id, cv2.CC_STAT_WIDTH]
        height = stats[component_id, cv2.CC_STAT_HEIGHT]
        area = stats[component_id, cv2.CC_STAT_AREA]
        print("Component", component_id,"Width:", width,"Height:", height,"area:", area)
        if width > 60 and height < 100 :
            mask[:] = 0
    cv2.imshow('mask-plain', mask)
    # Find_Line(mask)

    # len = []#记录边线丢失
    
    SXp = np.array([])
    
    i=1   
    #DJJ_HANG=480
    while i< DJJ_HANG:
        
        #从边上开始扫
        k=0
        while k< int(DJJ_LIE/2):
        #while j< DJJ_LIE:
            j=int(DJJ_LIE/2)-k
            left=0
            leftc[i]=left
            if (mask[i - 1][j] == 0) and (mask[i - 1][j - 1] == 255):
                left=j
                leftc[i]=left
                break
            
            k=k+1
        j=int(DJJ_LIE/2)
        #while j>int(DJJ_LIE*1/3):
        while j<DJJ_LIE:
            right=DJJ_LIE
            rightc[i]=right
            if (mask[i - 1][j-1] == 0) and (mask[i - 1][j] == 255):
                right = j
                rightc[i]=right
                break
            j=j+1
        
        #只有一根线的情况
        
        if abs(left-right)<50:
            if i>0:
                if(leftc[i]>leftc[i-1] and rightc[i]>rightc[i-1]):
                    #这里可能会反
                    right=DJJ_LIE
                if(leftc[i]<leftc[i-1] and rightc[i]<rightc[i-1]):
                    #这里可能会反
                    left=0
        
        medim[i]=int((left+right)/2)
        i=i+10
    myerror = 0
    #phmedim = phsf(medim)
    #for i in range(len(medim)-int(len(medim)/2)):
    for i in range(len(medim)):
        point=(int(medim[i]),i)
        #那个图是从上到下的所以翻一下
        	
        myerror = myerror + int(DJJ_LIE/2) -int(medim[len(medim)-i-1])
        cv2.circle(mask, point, 3, (255, 0, 0),2)
    #  img = [mask,mask3,mask4,mask5]
    cv2.imshow('mask2', mask)
    cv2.waitKey(1)
    #print(myerror)
    myerror = myerror - 10800
    print(myerror)
    return SX, myerror, SXp

lastSubDistance = 0
ImageCount = 0
lasterror = 0
DistanceTable = []
lasterror3 = 0
lasterror2 = 0
pid_controller = PIDController(Kp=0.5, Ki=0, Kd=0.1)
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
    	retval, img = cap.read()
    	height, width, _ = img.shape
 	#宽度
	new_width = 240
	#高度
	new_height = 100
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
        if myerror>200:
            myerror=200
        if myerror<-200:
            myerror=-200
        control_output = pid_controller.calculate(myerror)
        myerror = int(control_output/10)
        BASE_SPEED=20+100
	if myerror < 5 and myerror > -5:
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
	#ck.write('1')
        time.sleep(0.001)
        ck.write(chr(zuo_hou))
	#ck.write('1')
        time.sleep(0.001)
        ck.write(chr(you_hou))
	#ck.write('1')
        time.sleep(0.001)
        ck.write(chr(you_qian))
        time.sleep(0.001)
	ck.write('1')
        time.sleep(0.001)
        ck.write('c')
        time.sleep(0.001)
        ck.write('d')
        time.sleep(0.001)


    	if cv2.waitKey(1) == 27:
		break;
cap.release()
cv2.destroyAllWindows()
