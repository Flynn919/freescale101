import cv2
import numpy as np
import time
import socket
import json
from paddlex import create_model

class PrecisionDetector:
    def __init__(self, model_path, udp_port=5005):
        # 硬件加速初始化
        # 轻量化模型加载
        self.model = create_model(
            model_name='YOLOv3-MobileNetV3',
            model_dir=model_path
        )
        
        # UDP配置
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_address = ('127.0.0.1', udp_port)
        
        # 坐标校准参数
        self.offset_x = 0  # 中心点水平偏移补偿
        self.offset_y = 0  # 中心点垂直偏移补偿

        # 可视化设置
        self.colors = {
            'egg': (0, 128, 0),    # 蔬菜-深绿
            'meat': (139, 0, 0),   # 肉类-深红
            'default': (192, 192, 192)   # 默认灰
        }
        
        # 性能监控
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.socre_set=0.6
    def calibrate_center(self, x1, y1, x2, y2, img_width):
        """动态中心点校准系统"""
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2
        self.offset_x = int(img_width * 0.01)  # 1%宽度补偿
        return center_x + self.offset_x, center_y + self.offset_y

    def process_frame(self, frame):
        """增强型目标检测"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        lab = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2LAB)
        lab[:,:,0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(lab[:,:,0])
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        # 获取预测结果
        predictions = list(self.model.predict(enhanced, batch_size=1))
        
        # 检查预测结果是否为空
        if not predictions or len(predictions[0].get('boxes', [])) == 0:
            return None
        else:
            return predictions
     
    def format_detections(self, detections, frame_width):
        """格式化检测结果为可发送的数据结构，过滤置信度<50%的结果"""
        results = []
        for res in detections:
            for box in res.get('boxes', []):
                if 'coordinate' not in box:
                    continue
                # 过滤置信度小于50%的检测结果
                if box.get('score', 0) < self.socre_set:
                    continue
                    
                x1, y1, x2, y2 = map(int, box['coordinate'])
                center_x, center_y = self.calibrate_center(x1, y1, x2, y2, frame_width)
                
                results.append({
                    'class': box.get('label', 'unknown').split('_')[0],
                    'confidence': float(box.get('score', 0)),
                    'center_x': int(center_x),
                    'center_y': int(center_y),
                })
        return results

    def send_detections(self, detections):
        """通过UDP发送检测结果"""
        try:
            data = json.dumps({ 'detections': detections}).encode('utf-8')
            self.udp_socket.sendto(data, self.udp_address)
        except Exception as e:
            print(f"UDP发送失败: {e}")

    def draw_detections(self, frame, detections):
        """高精度绘制系统，过滤置信度<50%的结果"""
        img_h, img_w = frame.shape[:2]
        for res in detections:
            for box in res['boxes']:
                if 'coordinate' not in box:
                    continue
                # 过滤置信度小于50%的检测结果
                if (box.get('score', 0) < self.socre_set and box.get('classname', 0)!="oldman"):
                    continue
                x1, y1, x2, y2 = map(int, box['coordinate'])
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(img_w-1, x2), min(img_h-1, y2)
                center_x, center_y = self.calibrate_center(x1, y1, x2, y2, img_w)
                category = box.get('label', 'unknown').split('_')[0]
                score = box.get('score', 0)
                color = self.colors.get(category, self.colors['default'])
                thickness = max(1, int(img_w / 400))
                cv2.rectangle(frame, (x1, y1),(x2, y2), color, thickness)
                cv2.circle(frame, (center_x, center_y), thickness*3, (0, 0, 255), -1)
                label = f"{category} {score:.2f}"
                (label_w, label_h), _ = cv2.getTextSize(label,cv2.FONT_HERSHEY_SIMPLEX,0.5,thickness)
                overlay = frame.copy()
                cv2.rectangle(overlay,(x1, y1 - label_h - 7),(x1 + label_w + 5, y1),color, -1)
                alpha = 0.6
                cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
                cv2.putText(frame, label,(x1+3, y1-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5,(255, 255, 255), thickness)
        return frame
    def run(self):
        cap = cv2.VideoCapture("/dev/rui")
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        print("按Q退出")
        time.sleep(4)
        print(f"启动高精度检测系统 (UDP目标: {self.udp_address[0]}:{self.udp_address[1]})...")
        while True:
            ret, frame = cap.read()
            if not ret:
                print("模型摄像头打开失败")
                continue
            # 处理帧
            elif ret==True:
                pass
                #print("模型摄像头打开成功")
            raw_detections = self.process_frame(frame)
            if raw_detections:
                #print("raw_detections",raw_detections)
                formatted_detections = self.format_detections(raw_detections, frame.shape[1])
                #print( formatted_detections )
                self.send_detections(formatted_detections)
                # 可视化
                result_frame = self.draw_detections(frame.copy(), raw_detections)
                info = f"FPS: {self.fps:.1f} | 目标数: {len(formatted_detections)}"
                #cv2.putText(result_frame, info, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7,(0, 255, 0), 2)
                #cv2.imshow("Precision Detection", result_frame)
            elif raw_detections==None:
                empty_msg = json.dumps({"detections": []}).encode('utf-8')
                self.udp_socket.sendto(empty_msg, self.udp_address)
                #cv2.imshow("Precision Detection", frame)
            # 更新性能指标
            self.frame_count += 1
            elapsed = time.time() - self.start_time
            if elapsed >= 1.0:
                self.fps = self.frame_count / elapsed
                self.frame_count = 0
                self.start_time = time.time()
            # 显示信息
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break 
        cap.release()
        self.udp_socket.close()
        cv2.destroyAllWindows()
        print(f"系统关闭 | 最终帧率: {self.fps:.1f}")
if __name__ == "__main__":
    # Jetson优化配置
    import os
    os.environ["CUDA_VISIBLE_DEVICES"] = "0"
    detector = PrecisionDetector(
        model_path="/home/jetson/Desktop/bisaik/MobileNetV3/best3_model/inference",
        udp_port=5005  # 发送到本地5005端口
    )
    detector.run()
