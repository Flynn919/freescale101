import ocr_bmi_module
import cv2
key=1
while True:
    cap1 = cv2.VideoCapture("/dev/rui")
    ret, frame = cap1.read()
    if ret ==True and key==1:
         question_result = ocr_bmi_module.run_question_task(frame)
         #bmi_result = ocr_bmi_module.run_bmi_task(frame)
         #print("bmi_result",bmi_result)
         key=0
