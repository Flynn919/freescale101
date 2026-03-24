import os
import re
import cv2
import json
import glob
import time
import socket
import numpy as np
from paddlex import create_pipeline, create_model

class VisionSystem:
    def __init__(self, detector_model_path, ocr_enabled=True, udp_port=5005):
        # 硬件加速初始化
        os.environ["CUDA_VISIBLE_DEVICES"] = "0"
        
        # 目标检测模型初始化
        self.detector_model = create_model(
            model_name='YOLOv3-MobileNetV3',
            model_dir=detector_model_path
        )
        
        # OCR初始化
        self.ocr_enabled = ocr_enabled
        if ocr_enabled:
            self.ocr_pipeline = create_pipeline(pipeline="OCR")
            self.ocr_save_path = "/home/jetson/Desktop/shibie/yibaocuntupian"
            self.ocr_output_path = "./output"
            os.makedirs(self.ocr_save_path, exist_ok=True)
            os.makedirs(self.ocr_output_path, exist_ok=True)
        
        # UDP配置
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_address = ('127.0.0.1', udp_port)
        
        # 坐标校准参数
        self.offset_x = 0
        self.offset_y = 0

        # 可视化设置
        self.colors = {
            'egg': (0, 128, 0),
            'meat': (139, 0, 0),
            'default': (192, 192, 192)
        }
        
        # 性能监控
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.score_threshold = 0.6
        
        # 视频捕获对象
        self.cap = None

    # ========== 通用工具方法 ==========
    def get_next_image_index(self, path):
        """获取下一个图片序号"""
        existing_files = os.listdir(path)
        numbers = []
        for filename in existing_files:
            match = re.match(r"(\d+)\.jpg", filename)
            if match:
                numbers.append(int(match.group(1)))
        return max(numbers) + 1 if numbers else 1

    def preprocess_image_for_ocr(self, frame):
        """图像预处理"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        denoised = cv2.fastNlMeansDenoising(binary, None, 10, 7, 21)
        return denoised

    def calibrate_center(self, x1, y1, x2, y2, img_width):
        """动态中心点校准系统"""
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2
        self.offset_x = int(img_width * 0.01)
        return center_x + self.offset_x, center_y + self.offset_y

    def udp_receiver_once(self, port=9990):
        """接收一次UDP数据"""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(('127.0.0.1', port))
            sock.settimeout(1)  # 设置超时1秒
            try:
                data, addr = sock.recvfrom(1024)
                return data.decode('utf-8').strip()
            except socket.timeout:
                return None

    # ========== 目标检测相关方法 ==========
    def process_detection_frame(self, frame):
        """增强型目标检测"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        lab = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2LAB)
        lab[:,:,0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(lab[:,:,0])
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        predictions = list(self.detector_model.predict(enhanced, batch_size=1))
        return predictions if predictions and len(predictions[0].get('boxes', [])) > 0 else None
     
    def format_detections(self, detections, frame_width):
        """格式化检测结果"""
        results = []
        for res in detections:
            for box in res.get('boxes', []):
                if 'coordinate' not in box or box.get('score', 0) < self.score_threshold:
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

    def draw_detections(self, frame, detections):
        """绘制检测结果"""
        img_h, img_w = frame.shape[:2]
        for res in detections:
            for box in res['boxes']:
                if 'coordinate' not in box or (box.get('score', 0) < self.score_threshold and box.get('classname', 0) != "oldman"):
                    continue
                    
                x1, y1, x2, y2 = map(int, box['coordinate'])
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(img_w-1, x2), min(img_h-1, y2)
                center_x, center_y = self.calibrate_center(x1, y1, x2, y2, img_w)
                category = box.get('label', 'unknown').split('_')[0]
                score = box.get('score', 0)
                color = self.colors.get(category, self.colors['default'])
                thickness = max(1, int(img_w / 400))
                
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
                cv2.circle(frame, (center_x, center_y), thickness*3, (0, 0, 255), -1)
                
                label = f"{category} {score:.2f}"
                (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, thickness)
                overlay = frame.copy()
                cv2.rectangle(overlay, (x1, y1 - label_h - 7), (x1 + label_w + 5, y1), color, -1)
                alpha = 0.6
                cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
                cv2.putText(frame, label, (x1+3, y1-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), thickness)
        return frame

    # ========== OCR相关方法 ==========
    def process_frame_with_ocr(self, frame):
        """处理帧并进行OCR识别"""
        if not self.ocr_enabled:
            print("[WARNING] OCR功能未启用")
            return 0
            
        image_index = self.get_next_image_index(self.ocr_save_path)
        image_filename = os.path.join(self.ocr_save_path, f"{image_index}.jpg")
        
        processed_frame = self.preprocess_image_for_ocr(frame)
        cv2.imwrite(image_filename, processed_frame)
        print(f"[INFO] 已保存图片：{image_filename}")

        try:
            output = self.ocr_pipeline.predict(input=image_filename)
            if not output:
                print("[INFO] OCR 没有识别出任何内容。")
                return 0

            for res in output:
                res.print()
                res.save_to_img(save_path=self.ocr_output_path)
                res.save_to_json(save_path=self.ocr_output_path)

            print(f"[INFO] OCR 识别完成，结果保存至 {self.ocr_output_path}")
            return image_index

        except Exception as e:
            print(f"[ERROR] OCR 识别失败：{e}")
            return 0

    def parse_ocr_results(self, image_index):
        """解析OCR结果"""
        json_pattern = os.path.join(self.ocr_output_path, f"{image_index}_res*.json")
        json_files = glob.glob(json_pattern)
        
        if not json_files:
            print(f"[ERROR] 未找到图片 {image_index} 对应的JSON文件")
            return None

        json_file = json_files[0]
        print(f"\n[INFO] 正在解析文件: {json_file}")
        
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            text_lines = data.get("rec_texts", [])
            if not text_lines:
                print("[ERROR] JSON文件中没有识别文本内容")
                return None

            info = {
                'sex': None,
                'age': None,
                'height': None,
                'weight': None
            }

            for line in text_lines:
                line = line.lower().replace(" ", "")
                
                if not info['sex']:
                    if any(x in line for x in ["男", "male", "sex男"]):
                        info['sex'] = "男"
                    elif any(x in line for x in ["女", "female", "sex女"]):
                        info['sex'] = "女"

                if not info['age']:
                    age_match = re.search(r"(\d+)[岁年]|age[:：]?(\d+)", line)
                    if age_match:
                        info['age'] = int(age_match.group(1) or age_match.group(2))

                if not info['height']:
                    height_match = re.search(r"(\d+)cm|身高[:：]?(\d+)", line)
                    if height_match:
                        info['height'] = int(height_match.group(1) or height_match.group(2))

                if not info['weight']:
                    weight_match = re.search(r"(\d+)kg|体重[:：]?(\d+)", line)
                    if weight_match:
                        info['weight'] = int(weight_match.group(1) or weight_match.group(2))

            if None in [info['height'], info['weight']]:
                print("\n[ERROR] 缺少必要信息:")
                print(f"  身高: {info['height'] or '未识别'}")
                print(f"  体重: {info['weight'] or '未识别'}")
                return None

            height_m = info['height'] / 100
            bmi = info['weight'] / (height_m ** 2)

            result = {
                'sex': info['sex'] or '未知',
                'age': info['age'] or '未知',
                'height': info['height'],
                'weight': info['weight'],
                'bmi': round(bmi, 2)
            }

            print("\n========== 解析结果 ==========")
            print(f"性别: {result['sex']}")
            print(f"年龄: {result['age']}")
            print(f"身高: {result['height']}cm")
            print(f"体重: {result['weight']}kg")
            print(f"BMI: {result['bmi']:.2f}")
            print("==============================")
            
            return result

        except Exception as e:
            print(f"[ERROR] 解析JSON时出错: {e}")
            return None

    # ========== 主运行逻辑 ==========
    def run(self, video_source="/dev/rui"):
        """运行主程序"""
        self.cap = cv2.VideoCapture(video_source)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("系统控制:")
        print("  等待UDP信号:")
        print("    '0' - 目标检测模式")
        print("    '1' - OCR模式")
        print("  按Q键退出")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("无法读取摄像头画面")
                continue

            # 接收UDP信号
            ocr_signal = self.udp_receiver_once()
            
            # 处理OCR信号
            if ocr_signal == '1' and self.ocr_enabled:
                image_index = self.process_frame_with_ocr(frame)
                if image_index:
                    bmi_info = self.parse_ocr_results(image_index)
                    # 准备UDP发送数据
                    if bmi_info:
                        ok_or_no = 'Y'
                        if bmi_info['bmi'] < 18.5:
                            sign = 'A'  # 偏瘦
                        elif 18.5 <= bmi_info['bmi'] <= 24:
                            sign = 'B'  # 正常
                        elif 24 < bmi_info['bmi'] <= 28:
                            sign = 'C'  # 过重
                        else:
                            sign = 'D'  # 肥胖
                    else:
                        ok_or_no = 'N'
                        sign = 'A'  # 默认值  
                    detection = [{
                        'class': 'ocr',
                        'confidence': ok_or_no,
                        'center_x': sign,
                        'center_y': 0
                    }]
                    self.send_detections(detection)
                else:
                    ok_or_no = 'N'
                    sign = 'A'  # 默认值  
                    detection = [{
                        'class': 'ocr',
                        'confidence': ok_or_no,
                        'center_x': sign,
                        'center_y': 0
                    }]
                    self.send_detections(detection)
                cv2.imshow("Vision System", frame)
            # 处理目标检测信号
            elif ocr_signal == '0':
                raw_detections = self.process_detection_frame(frame)
                if raw_detections:
                    formatted_detections = self.format_detections(raw_detections, frame.shape[1])
                    self.send_detections(formatted_detections)
                    result_frame = self.draw_detections(frame.copy(), raw_detections)
                    
                    info = f"FPS: {self.fps:.1f} | 目标数: {len(formatted_detections)}"
                    cv2.putText(result_frame, info, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.imshow("Vision System", result_frame)
                else:
                    empty_msg = json.dumps({"detections": []}).encode('utf-8')
                    self.udp_socket.sendto(empty_msg, self.udp_address)
                    cv2.imshow("Vision System", frame)
            # 默认显示
            else:
                cv2.imshow("Vision System", frame)
            # 更新性能指标
            self.frame_count += 1
            elapsed = time.time() - self.start_time
            if elapsed >= 1.0:
                self.fps = self.frame_count / elapsed
                self.frame_count = 0
                self.start_time = time.time()
            # 退出检测
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        self.cap.release()
        self.udp_socket.close()
        cv2.destroyAllWindows()
        print(f"系统关闭 | 最终帧率: {self.fps:.1f}")
if __name__ == "__main__":
    # Jetson优化配置
    import os
    os.environ["CUDA_VISIBLE_DEVICES"] = "0"
    
    system = VisionSystem(
        detector_model_path="/home/jetson/Desktop/bisai/MobileNetV3/best3_model/inference",
        ocr_enabled=True,
        udp_port=5005
    )
    system.run()