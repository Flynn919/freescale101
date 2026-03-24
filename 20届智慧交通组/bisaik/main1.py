import serial
import time
ck = serial.Serial("/dev/ttyTHS0", 115200, timeout=0.001)
while True:
    right_front=1000
    left_rear=1000
    right_rear=1000
    left_front=1000
    control_message = f"@A{right_front}B{left_rear}C{right_rear}D{left_front}&%\n"
    #A+  B- C+ D- 
    print(control_message)
    ck.write(control_message.encode())
    '''
    for i in range(500,2301,2):
       right_rear=i
       time.sleep(0.1)
       control_message = f"@A{right_front}B{left_rear}C{right_rear}D{left_front}&%\n"
       print(control_message)
       ck.write(control_message.encode())
    '''
    '''
    error=10
    
    if abs(error)==0 or abs(error)==1 or abs(error)==2 :
        straight, spin = 900, 0
        translation=0
    elif abs(error)==3 or abs(error)==4 or abs(error)==5:
        straight = 900
        spin = 350 if error < 0 else -320 if error > 0 else 0
        translation=0
    elif abs(error)==6 or abs(error)==7 or abs(error)==8 or abs(error)==9:
        straight = 600
        #左转spin为- 右转spin是+
        spin = 700 if error < 0 else -650 if error > 0 else 0
        translation=0
    elif abs(error)>9: 
        translation=0
        straight = 0
        spin = -1300 if error > 0 else 1250
    if abs(error)==0 or abs(error)==1 or abs(error)==2 :
        straight, spin = 1000, 0
        translation=0
    elif abs(error)==3 or abs(error)==4 or abs(error)==5:
        straight = 1000
        spin = 350 if error < 0 else -320 if error > 0 else 0
        translation=0
    elif abs(error)==6 or abs(error)==7 or abs(error)==8 or abs(error)==9:
        straight = 600
        #左转spin为- 右转spin是+
        spin = 700 if error < 0 else -650 if error > 0 else 0
        translation=0
    elif abs(error)>9: 
        translation=0
        straight = 0
        spin = -1300 if error > 0 else 1250
    if abs(error)==0 or abs(error)==1 or abs(error)==2 :
        straight, spin = 1000, 0
        translation=0
    elif abs(error)==3 or abs(error)==4 or abs(error)==5:
        straight = 1000
        spin = 350 if error < 0 else -320 if error > 0 else 0
        translation=0
    elif abs(error)==6 or abs(error)==7 or abs(error)==8 or abs(error)==9:
        straight = 600
        #左转spin为- 右转spin是+
        spin = 680 if error < 0 else -630 if error > 0 else 0
        translation=0
    elif abs(error)>9: 
        translation=0
        straight = 0
        spin = -1270 if error > 0 else 1220
    if abs(error)==0 or abs(error)==1 or abs(error)==2 :
        straight1, spin1 = 800, 0
        translation=0
    elif abs(error)==3 or abs(error)==4 or abs(error)==5:
        straight1 = 850
        spin1 = 350 if error < 0 else -320 if error > 0 else 0
        translation=0
    elif abs(error)==6 or abs(error)==7 or abs(error)==8 or abs(error)==9:
        straight1 = 850
        #左转spin为- 右转spin是+
        spin1 = 400 if error < 0 else -350 if error > 0 else 0
        translation=0
    elif abs(error)>9: 
        translation=0
        straight1 = 0
        spin1 = -1100 if error > 0 else 1050
    right_front = int(straight - spin+translation)
    left_rear = int(straight+50 + spin+translation)
    right_rear = int(straight - spin-translation)
    left_front = int(straight+50 + spin-translation)
    
    left_front1 = int(straight1+50 + spin1-translation)
    right_front1 = int(straight1 - spin1+translation)
    left_rear1 = int(straight1+50 + spin1+translation)
    right_rear1 = int(straight1 - spin1-translation)   
   # right_front = 	650
  #  left_rear =	1400
   # right_rear = 650
    #left_front =1400
    #A右前 B左后 C 右后 D左前
    time.sleep(0.1)
    #control_message = f"@A{0}B{left_rear}C{right_rear}D{left_front}&%\n"
    control_message = f"@A{right_front}B{left_rear}C{right_rear}D{left_front}&%\n"
    control_message1=f"@A{right_front1}B{left_rear1}C{right_rear1}D{left_front1}&%\n"
    print("control_message",control_message)
    print("control_message1",control_message1)
    #ck.write(control_message.encode())
    '''