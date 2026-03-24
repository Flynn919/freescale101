import cv2
import numpy as np
import socket
import time

class LaneProcess:
    def __init__(self):
        # UDP socket initialization
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_address = ('127.0.0.1', 9998)
        
        # Configuration
        self.flag_message_prefix = "@F"
        self.flag_message_suffix = "&%"
        self.Flag = 'T'
        self.command = 0
        self.error_limit = 8
        self.running = True  # Control flag for graceful exit
        
        # HSV color range for lane detection
        self.color_low = np.array([10, 49, 0])
        self.color_high = np.array([35, 180, 255])
        
        # Morphology kernel
        self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))

    def mid(self, follow, mask, img):
        height, width = follow.shape[:2]
        half = width // 2
        mid_output1 = 0
        
        for y in range(height - 1, 0, -1):
            # Determine search scales based on position
            if y == height - 1:
                left, right = 0, width - 1
                left_scale, right_scale = 0.5, 0.5
            elif left == 0 and right == width - 1:
                left_scale, right_scale = 0.25, 0.25
            elif left == 0:
                left_scale, right_scale = 0.25, 0.2
            elif right == width - 1:
                left_scale, right_scale = 0.2, 0.25
            else:
                left_scale, right_scale = 0.2, 0.2

            # Search left and right ranges
            left_range = mask[y][max(0, left - int(left_scale * width)):min(left + int(left_scale * width), width - 1)]
            right_range = mask[y][max(0, right - int(right_scale * width)):min(right + int(right_scale * width), width - 1)]

            # Update left and right positions
            if not (left_range == np.zeros_like(left_range)).all():
                left = int((max(0, left - int(left_scale * width)) + np.average(np.where(left_range == 255))) * 0.4 + left * 0.6)
            if not (right_range == np.zeros_like(right_range)).all():
                right = int((max(0, right - int(right_scale * width)) + np.average(np.where(right_range == 255))) * 0.4 + right * 0.6)
            mid = (left + right) // 2
            cv2.circle(img, (mid, int(y / 99 * follow.shape[0])), 1, 255, -1)
            # Collect mid points for error calculation
            '''
            if y == 50:  # First reference point
                mid_output1 += mid
            elif y == 56:  # Second reference point
                mid_output1 += mid
            '''
            
            if y == 50:  # First reference point
                mid_output1 += mid
            elif y == 55:  # Second reference point
                mid_output1 += mid
            
        mid_output1 = int(mid_output1 * 0.5)
        ref_point_y = int(0.74 * follow.shape[0])
        # Draw reference points
        '''
        cv2.circle(follow, (mid_output1, ref_point_y), 5, 255, -1)
        cv2.circle(img, (mid_output1, ref_point_y), 3, 255, -1)
        cv2.line(img, (mid_output1, 0), (mid_output1, img.shape[0]), 255, 3)
        cv2.line(img, (0, 50), (img.shape[1], 50), 255, 2)
        cv2.line(img, (0, 55), (img.shape[1], 55), 255, 2)
        cv2.imshow("follow", follow)
        cv2.imshow("img",img)
        cv2.line(img, (mid_output1, 0), (mid_output1, img.shape[0]), 255, 3)
        '''
        error = half - mid_output1

        return follow, error, img

    def count_pixels(self, arr, row_start, row_end, col_start, col_end, target_value):
        # Optimized pixel counting using numpy
        region = arr[row_start:row_end, col_start:col_end]
        return np.count_nonzero(region == target_value)
    def apply_median_filter(self, mask, kernel_size=3, iterations=1):
        """
        中值滤波 + 形态学开闭运算强化去噪
        :param iterations: 形态学操作迭代次数
        """
        filtered = cv2.medianBlur(mask, kernel_size)
        kernel = np.ones((kernel_size, kernel_size), np.uint8)
        filtered = cv2.morphologyEx(filtered, cv2.MORPH_CLOSE, kernel, iterations=iterations)
        filtered = cv2.morphologyEx(filtered, cv2.MORPH_OPEN, kernel, iterations=iterations)
        return filtered
    def laneprocess(self, frame):
        frame = cv2.resize(frame, (100, 100))
        img_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Create and clean mask
        mask = cv2.inRange(img_hsv, self.color_low, self.color_high)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self.kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)

        # Apply mask and threshold
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        yellow_area = cv2.bitwise_and(gray, gray, mask=mask)
        _, otsu_mask = cv2.threshold(yellow_area, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        otsu_mask = cv2.inRange(img_hsv, self.color_low, self.color_high)
         



        follow = otsu_mask.copy()
        follow, error, img = self.mid(follow, otsu_mask, frame)



        if abs(error)==0 or abs(error)==1 or abs(error)==2 :
            straight, spin = 1000, 0
            translation=0
        elif abs(error)==3 or abs(error)==4 or abs(error)==5:
            straight = 1000
            spin = 350 if error < 0 else -320 if error > 0 else 0
            translation=0
        elif abs(error)==6 or abs(error)==7 or abs(error)==8 or abs(error)==9:
            straight = 850
            #左转spin为- 右转spin是+
            spin = 700 if error < 0 else -650 if error > 0 else 0
            translation=0
        elif abs(error)>9: 
            translation=0
            straight = 0
            spin = -1300 if error > 0 else 1250
        #print("countbai ",countbai )
        if self.running:  # Only calculate if not exiting
            left_front = int(straight+50 + spin-translation)
            right_front = int(straight - spin+translation)
            left_rear = int(straight+50 + spin+translation)
            right_rear = int(straight - spin-translation)

        '''
        elif self.running and self.Flag == 'T':  # Only calculate if not exiting
            left_front = int(straight + spin-translation-200)
            right_front = int(straight - spin+translation-200)
            left_rear = int(straight + spin+translation-200)
            right_rear = int(straight - spin-translation-200)
        '''
        countsb = self.count_pixels(otsu_mask, 0, 10, 40, 80, 255)
        countzb = self.count_pixels(otsu_mask, 10, 11, 0, 99, 255)
        countxb = self.count_pixels(otsu_mask, 60, 62, 0, 99, 255)
        counth =  self.count_pixels(otsu_mask, 50, 60, 0, 99, 0)
        countbai = self.count_pixels(otsu_mask, 0, 60, 15, 90, 255)
        


        '''
        print("countsb",countsb)
        print("countzb",countzb)
        print("countxb",countxb)
        print("counth",counth)
        '''
        '''
        if self.command == 1 and self.Flag == 'F':
            self.command = 0   
        if  countbai>=240 and self.Flag=='T':
            self.command = 1
            self.Flag = 'F'
            left_front = right_front = left_rear = right_rear = 0  
        print("self.Flag",self.Flag)   
        '''
        control_message = f"@A{right_front}B{left_front}C{right_rear}D{left_rear}&%\n"
        flag_message = f"@F{self.command}&%"
        #print("flag_message",flag_message)
        if flag_message == "@F1&%":
            #print("yyyyyyyyyyyyyy")
            for _ in range(3):  # Send stop command twice for reliability
                self.send_message(flag_message)
                self.send_message("@A0B0C0D0&%\n")
        elif flag_message == "@F0&%":
            #print("xxxxxxxxx")
            self.send_message(flag_message)
            self.send_message(control_message)



    def send_message(self, message):
        try:
            self.udp_socket.sendto(message.encode('utf-8'), self.udp_address)
        except Exception as e:
            print(f"发送消息时出错: {e}")

    def lane(self, ret, frame):
        if ret:
            self.laneprocess(frame)
            
        else:
            print("巡线摄像头打开失败")

    def cleanup(self):
        """Properly clean up resources"""
        self.running = False
        if hasattr(self, 'udp_socket'):
            self.udp_socket.close()
if __name__ == "__main__":
    lane_processor = LaneProcess()
    try:
        cap1 = cv2.VideoCapture("/dev/new")
        if not cap1.isOpened():
            print("Error: 巡线摄像头打不开")
            exit(1)
        print("巡线程序启动,按ESC键或Ctrl+C退出...")
        while lane_processor.running:
            ret, frame = cap1.read()
            if not ret:
                print("Warning: 未接收到帧")
                time.sleep(0.01)
                continue
            elif ret==True:
                #print("巡线摄像头打开成功")
                lane_processor.lane(ret, frame)
            if cv2.waitKey(1) == 27:  # ESC key
                print("检测到ESC键,准备退出...")
                continue
    except KeyboardInterrupt:
        print("\n检测到Ctrl+C,准备退出...")
    except Exception as e:
        print(f"程序运行出错: {e}")
    finally:
        lane_processor.cleanup()
        if 'cap' in locals() and cap.isOpened():
            cap.release()
        cv2.destroyAllWindows()
        print("程序已安全退出")













        '''
        # 获取连通域信息
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(otsu_mask, connectivity=8)
        # 创建新的二值图像，初始化为全黑
        filtered_mask = np.zeros_like(otsu_mask)
        # 设置最小面积阈值
        min_area = 205
        # 遍历所有连通域（跳过背景，标签为0）
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            print(f"连通域 {i}:")
            print(f"  面积: {area} 像素")
            print(f"  外接矩形: x={stats[i, cv2.CC_STAT_LEFT]}, y={stats[i, cv2.CC_STAT_TOP]}, "
                f"width={stats[i, cv2.CC_STAT_WIDTH]}, height={stats[i, cv2.CC_STAT_HEIGHT]}")
            print(f"  质心坐标: ({centroids[i][0]:.2f}, {centroids[i][1]:.2f})")
            # 只保留面积大于等于180的连通域
            if area >= min_area:
                filtered_mask[labels == i] = 255
        # Calculate error using the filtered mask
        follow = filtered_mask.copy()
        follow, error, img = self.mid(follow, filtered_mask, frame)
        cv2.imshow("filtered_mask",follow)
        '''