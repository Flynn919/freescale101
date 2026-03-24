import cv2
import os

def nothing(x):
    pass
def procecss_camera():
    flag=0
    RunPath = os.path.dirname(os.path.realpath(__file__))
    model_path = os.path.join(RunPath, 'Model')
    # 检查路径是否存在
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"路径不存在: {model_path}")
    # 获取模板类别和数量
    TypeName = os.listdir(model_path)
    TypeNumber = len(TypeName)
    # 存储每个模板类别的模型数据
    ModelData = {}
    for i in TypeName:
        type_path = os.path.join(model_path, i)
        ModelData[i] = os.listdir(type_path)
    # 打开摄像头并设置自动聚焦
    cap4 = cv2.VideoCapture("/dev/luo")#等待填写
    cap4.set(cv2.CAP_PROP_AUTOFOCUS, 1)  # 启用自动聚焦
    #print("ING…\n")
    found=False
    for i in range(0,10,1):
        # 获取阈值
        threshold =  58/ 100
        ret, img = cap4.read()
        if ret ==False:
            print("模板匹配摄像头打开失败") 
            continue
        # 缩放图像
        if ret==True:
            print("模板匹配摄像头打开成功")
        scale_percent = 200  # 调整这个百分比以模拟不同距离
        width = int(img.shape[1] * scale_percent / 100)
        height = int(img.shape[0] * scale_percent / 100)
        img = cv2.resize(img, (width, height), interpolation=cv2.INTER_AREA)
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        found = False
        for Types in TypeName:
            for number in ModelData[Types]:
                path_Model = os.path.join(model_path, Types, number)
                try:
                    Model = cv2.imread(path_Model)
                    if Model is None:
                        print(f"无法读取文件 {path_Model}")
                        continue
                except Exception as e:
                    print(f"无法读取文件 {path_Model}: {e}")
                    continue
            Model_gray = cv2.cvtColor(Model, cv2.COLOR_BGR2GRAY)
            # 获取模板和图像的尺寸
            h_model, w_model = Model_gray.shape[:2]
            h_img, w_img = img_gray.shape[:2]
            # 进行模板匹配
            res = cv2.matchTemplate(img_gray, Model_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
            # 匹配阈值判断
            if max_val >= threshold:
                found = True
                # 获取匹配位置和大小
                top_left = max_loc
                bottom_right = (top_left[0] + w_model, top_left[1] + h_model)
                # 在图像上标记匹配结果
                cv2.rectangle(img, top_left, bottom_right, (0, 255, 0), 3)
                cv2.putText(img, Types, (top_left[0], top_left[1] - 20), cv2.FONT_HERSHEY_DUPLEX, 1.5, (0, 0, 0), 2)
                # 检测物体大小差异
                if h_model > h_img * 0.8 or w_model > w_img * 0.8:
                        print("Large Object")
                    #cv2.putText(img, "Large Object", (top_left[0], top_left[1] + h_model + 30),cv2.FONT_HERSHEY_DUPLEX,1.5, (0, 0, 0), 2)
                elif h_model < h_img * 0.2 or w_model < w_img * 0.2:
                        print("Small Object")
                    #cv2.putText(img, "Small Object", (top_left[0], top_left[1] + h_model + 30),cv2.FONT_HERSHEY_DUPLEX, 1.5, (0, 0, 0), 2)
                # 输出左转或右转
                if Types == 'left':
                    #cv2.putText(img, "left", (top_left[0], top_left[1] - 20), cv2.FONT_HERSHEY_DUPLEX, 1.5,  (0, 0, 0),2)
                    print("检测结果为1")  # 输出1表示左转
                    flag=1
                    break
                elif Types == 'right':
                    #cv2.putText(img, "right", (top_left[0], top_left[1] - 20), cv2.FONT_HERSHEY_DUPLEX, 1.5,(0, 0, 0),2)
                    print("检测结果为2")  # 输出2表示右转
                    flag=2
                    break
        #cv2.imshow('frame', img)
        if cv2.waitKey(1) == ord('q'):
            break
    # 释放摄像头并关闭所有窗口
    cap4.release()
    cv2.destroyAllWindows()
    return flag
