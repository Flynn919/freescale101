#include "main.h"

#include "usb_bsp.h"
#include "usbh_core.h"
#include "usbh_usr.h"
#include "usbh_hid_core.h"

int A_place,B_place,C_place,D_place,StepA_place,StepB_place;
int A_num,B_num,C_num,D_num,StepA_num,StepB_num;
int X_place,Y_place,Z_place,H_place,R_place;
int X_num,Y_num,Z_num,H_num,R_num;
int duoji_jishu1;
int duoji_jishu2;
__ALIGN_BEGIN USB_OTG_CORE_HANDLE USB_OTG_Core_dev __ALIGN_END;
__ALIGN_BEGIN USBH_HOST USB_Host __ALIGN_END;
extern HID_Machine_TypeDef HID_Machine;
float32_t SpeedA;
float32_t SpeedB;
float32_t SpeedC;
float32_t SpeedD;//电机速度（实际为编码器的读值，非实际速度）
void clear_blank(char *a);
int search_array( char *a, int n, char x ); 
int get_array_number( char *a, int start , int place);  
void ArmData_Handler(void);
void duoji_test(u8 id,int highpwm,int lowpwm,int step);
void go_motor(int16_t A,int16_t B,int16_t C,int16_t D);
void SpeedData_Handler(void);
void StepMotor_Handler(void);
int time=1000;
void Encoder(void);
float Ds;
char State='N';
int C_O_Flag=1;
//第二个沙包推送
void Push_1(void)
{
	duoji_doing_set(2,2500,2000);//第一级下推
	Delay_ms(3000);							//等待沙包下落
	duoji_doing_set(2,1833,800);//回正
}
////第三个沙包推送
//void Push_2(void)
//{
//	duoji_doing_set(2,1780,2000);//第一级下推
//	Delay_ms(2500);							//等待沙包下落
////	duoji_doing_set(1,1500,800);
////	Delay_ms(500);
//	duoji_doing_set(1,2500,2000);//第二级下推
//	Delay_ms(2500);							//等待沙包下落
//	duoji_doing_set(1,1300,800);//回正
//}
////第四个沙包推送
//void Push_3(void)
//{
//	duoji_doing_set(1,2500,2000);//第一级下推
//	Delay_ms(2500);							//等待沙包下落
////	duoji_doing_set(1,1500,800);
////	Delay_ms(500);
//	duoji_doing_set(2,2500,2000);//第二级下推
//	Delay_ms(2500);							//等待沙包下落
//	duoji_doing_set(2,1300,800);//回正
//}

void Far_Throw(void)
{	
	 	//发射一个沙包1.5-1.8米距离 舵机35-180
	 duoji_doing_set(4,1833,600);//发射舵机初始到180度
	 Delay_ms(2000);
	 //duoji_doing_set(4,1833-7.04*165,1800);//发射舵机车到35度 度数越小 力度越大
	duoji_doing_set(4,1833-7.04*170,1800);
	 Delay_ms(3000);
	 duoji_doing_set(4,1833,600);//发射舵机回到180度
}

void Close_Throw(void)
{
		//发射一个沙包1.1-1.3米距离 舵机100-180
	 duoji_doing_set(4,1833,600);//发射舵机初始到180度
	 Delay_ms(2000);
	 duoji_doing_set(4,1833-7.04*140,1500);//发射舵机到56度 蓄力
	 Delay_ms(3000);
	 duoji_doing_set(4,1833,600);//发射舵机初始到180度
}

void Throw_Init(void)
{
	duoji_doing_set(4,1833,600);//发射舵机初始到180度
	duoji_doing_set(2,1833,600);//推沙包舵机初始到135度,待调试
  duoji_doing_set(0,1166,600);//吸盘舵机初始化到90度
	Delay_ms(3000);//等待初始化
}

void clear_blank(char *a)
{
	int i=0, j=0;
	for (i = 0; i < strlen(a); i++) {
		if (a[i] != ' ') {
			a[j++] = a[i];
		}
		else if(a[i]==' '){
			continue;
		}
	}
	a[j] = '\0';
}
//查找特殊字符函数
int search_array( char *a, int n, char x )
{
  int i,x_Tab_dowm;
  int flag=-1;
	
  x_Tab_dowm=x+32;
	
  for(i=0;i<n;i++)
  {
    if(a[i]==x)
	{
		flag=1;
		break;
	}
	
	else if(a[i]==x_Tab_dowm)
	{
		flag=1;
		break;
	}

  }
  if(flag==1)
  	return i;
  else
  	return flag;
}
//读取特定字符后面的数据，然后转换成 int 类型
int get_array_number(char *a, int start, int place) 
{
    int temp=0, mi = 0, di = 0, result = 0, real_place = 0, i = 0,is_neg=0;
    // 从起始位置开始，遍历指定的长度，判断每个字符是否在 0 到 9 之间，如果是则累计长度
    for (i = 0; i < place; i++) {
        if ( ('0' <= a[start + i + 1]) && (a[start + i + 1] <= '9') ) { real_place++; }
        if ( ('A' <= a[start + i + 1]) && (a[start + i + 1]<= 'z') ) { break; }
        if ( a[start + i + 1] == '-' ) { is_neg=1;} 
        if  (a[start + i + 1] == '\0' ){ break; } 
    }
    // 如果是提取负整数，将结果初始化为 0，然后将每个数字乘以-1，最后将结果取反
    if(is_neg==1)
		{
        for (i = 0; i < real_place; i++) 
			  {
            mi = pow(10, real_place - i-1 );
            di = (a[start + i+2] - '0');
            temp = di * mi;
            result = -temp +result;
        }
    }
		else 
    { // 如果不是提取负整数，按照正常方式提取数字
        for (i = 0; i < real_place; i++)
				{
            mi = pow(10, real_place - i - 1);
            di = (a[start + i + 1] - '0');
            temp = di * mi;
            result = temp + result;
				} 
    }
    return result;
}
void TIM8_Init(void)
{
    // 1. 初始化结构体
    TIM_TimeBaseInitTypeDef TIM_TimeBaseStruct;
    NVIC_InitTypeDef NVIC_InitStruct;
    // 2. 使能时钟（TIM8是APB2外设）
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_TIM8, ENABLE);
    // 3. 定时器基础配置
    TIM_TimeBaseStruct.TIM_Prescaler = 168 - 1;       // 分频后时钟 = 168MHz / 168 = 1MHz
    TIM_TimeBaseStruct.TIM_Period = 50000 - 1;        // 自动重装载值（决定定时周期）
    TIM_TimeBaseStruct.TIM_ClockDivision = TIM_CKD_DIV1;
    TIM_TimeBaseStruct.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseStruct.TIM_RepetitionCounter = 0;     // 高级定时器特有，设为0
    TIM_TimeBaseInit(TIM8, &TIM_TimeBaseStruct);
    // 4. 清除中断标志并启用中断
    TIM_ClearFlag(TIM8, TIM_FLAG_Update);
    TIM_ITConfig(TIM8, TIM_IT_Update, ENABLE);
    // 5. 配置NVIC中断优先级（与Timer_Init风格一致）
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);
    NVIC_InitStruct.NVIC_IRQChannel = TIM8_UP_TIM13_IRQn;   // TIM8更新中断
    NVIC_InitStruct.NVIC_IRQChannelPreemptionPriority = 2;
    NVIC_InitStruct.NVIC_IRQChannelSubPriority = 2;
    NVIC_InitStruct.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStruct);
    // 6. 启动定时器
    TIM_Cmd(TIM8, ENABLE);
}

int16_t EncoderA_Get()
{
	int16_t Temp;
	Temp = TIM_GetCounter(TIM2);
	TIM_SetCounter(TIM2, 0);
	return Temp;
}
int16_t EncoderB_Get()
{
	int16_t Temp;
	Temp = TIM_GetCounter(TIM3);
	TIM_SetCounter(TIM3, 0);
	return Temp;
}
int16_t EncoderC_Get()
{
	int16_t Temp;
	Temp = TIM_GetCounter(TIM4);
	TIM_SetCounter(TIM4, 0);
	return Temp;
}
int16_t EncoderD_Get()
{
	int16_t Temp;
	Temp = TIM_GetCounter(TIM5);
	TIM_SetCounter(TIM5, 0);
	return Temp;
}
void go_motor(int16_t A,int16_t B,int16_t C,int16_t D)
{
		MOTOR_A_SetSpeed(-A);
		MOTOR_B_SetSpeed(B);
		MOTOR_C_SetSpeed(-C);
		MOTOR_D_SetSpeed(D);	
}
void go_motor_close(int16_t A,int16_t B,int16_t C,int16_t D)
{
		MOTOR_A_SetSpeed_Close(-A,SpeedA);
		MOTOR_B_SetSpeed_Close(B,-SpeedB);
		MOTOR_C_SetSpeed_Close(-C,SpeedC);
		MOTOR_D_SetSpeed_Close(D,-SpeedD);
}
void TIM8_UP_TIM13_IRQHandler(void) 
{ 
  if(TIM_GetITStatus(TIM8, TIM_IT_Update) == SET)
	{
					SpeedA=EncoderA_Get();
					SpeedB=EncoderB_Get();
					SpeedC=EncoderC_Get();
					SpeedD=EncoderD_Get();
			  
			int rawSpeedA = EncoderA_Get();
      int rawSpeedB = EncoderB_Get();
      int rawSpeedC = EncoderC_Get();
      int rawSpeedD = EncoderD_Get();
			
			if(C_O_Flag == 1)
			{	
				MOTOR_A_SetSpeed_Close(-A_num, (float)rawSpeedA);
				MOTOR_B_SetSpeed_Close(B_num, (float)-rawSpeedB);  // 注意：SpeedB 已经是负值
				MOTOR_C_SetSpeed_Close(-C_num, (float)rawSpeedC);
				MOTOR_D_SetSpeed_Close(D_num, (float)-rawSpeedD);  // 注意：SpeedD 已经是负值		
			}
			
			Ds+=(SpeedA-SpeedB+SpeedC-SpeedD)*0.005f;		
			TIM_ClearITPendingBit(TIM8,TIM_IT_Update);
	}	
	//TIM8->SR&=~(1<<0);	  
}
//舵机驱动
void ArmData_Handler(void)
{
    if(Serial_RxFlag1 == 1)
		{
			clear_blank(Serial_RxPacket1);
			X_place=search_array(Serial_RxPacket1,100,'X');
			Y_place=search_array(Serial_RxPacket1,100,'Y');
			Z_place=search_array(Serial_RxPacket1,100,'Z');
			H_place=search_array(Serial_RxPacket1,100,'H');
      R_place=search_array(Serial_RxPacket1,100,'R');			
			X_num = get_array_number(Serial_RxPacket1, X_place, 100);
			Y_num = get_array_number(Serial_RxPacket1, Y_place, 100);
			Z_num = get_array_number(Serial_RxPacket1, Z_place, 100);
		  H_num = get_array_number(Serial_RxPacket1, H_place, 100);
			R_num = get_array_number(Serial_RxPacket1, R_place, 100);
			kinematics_move(X_num,Y_num,Z_num,1000);
			if(H_num==1)
			{
				duoji_doing_set(5,500,0);
			  SERVO0_PIN_SET(Bit_SET);
			}	
			if(R_num==1)
			{
				for(duoji_jishu1=1000;duoji_jishu1<=1230;duoji_jishu1+=20)
        {
				  duoji_doing_set(2,duoji_jishu1,0);
					Delay_ms(80);
				}
    		for(duoji_jishu2=1400;duoji_jishu2<=1700;duoji_jishu2+=20)
				{
				  duoji_doing_set(3,duoji_jishu2,0);//升降舵机，pwm值增大，向上运动
     			duoji_doing_set(4,duoji_jishu2,0);//升降舵机，pwm值增大，向上运动
					Delay_ms(80);
				}
			}
			Serial_RxFlag1 = 0;
		}
}
//步进电机驱动
void StepMotor_Handler(void)
{
		if(Serial_RxFlag == 1)
		{
				 clear_blank(Serial_RxPacket);
				 StepA_place=search_array(Serial_RxPacket,100,'A');
				 StepB_place=search_array(Serial_RxPacket,100,'B');
				 StepA_num = get_array_number(Serial_RxPacket, StepA_place, 100);
				 StepB_num = get_array_number(Serial_RxPacket, StepB_place, 100);
			   
         Stepper_Motor_Run_1(StepA_num);
				 Stepper_Motor_Run_2(StepB_num);
			
         Serial_RxFlag = 0;
		}
}
//麦轮电机驱动
void SpeedData_Handler(void)
{
		 if(Serial_RxFlag2 == 1)
			{
					 clear_blank(Serial_RxPacket2);
					 A_place=search_array(Serial_RxPacket2,100,'A');
					 B_place=search_array(Serial_RxPacket2,100,'B');
					 C_place=search_array(Serial_RxPacket2,100,'C');
					 D_place=search_array(Serial_RxPacket2,100,'D');
					 A_num = get_array_number(Serial_RxPacket2, A_place,100);
					 B_num = get_array_number(Serial_RxPacket2, B_place,100);
					 C_num = get_array_number(Serial_RxPacket2, C_place,100);
					 D_num = get_array_number(Serial_RxPacket2, D_place,100); 	
						
				if(C_O_Flag == 0)
				{
						MOTOR_A_SetSpeed(-A_num);
						MOTOR_B_SetSpeed(B_num);
						MOTOR_C_SetSpeed(-C_num);
						MOTOR_D_SetSpeed(D_num);
				}
						Serial_RxFlag2 = 0;
						//uart6_send_byte('w');
			}
		
}
void Servo_Control(int Servo_0,int Servo_1,int Servo_2)
{
			sprintf((char *)cmd_return, "{#000P%04dT%04d! #001P%04dT%04d! #002P%04dT%04d!}",
	Servo_0, time,Servo_1, time,Servo_2,time);
  zx_uart_send_str(cmd_return);
}

int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);

	TIM8_Init();
	Delay_ms(5);
	SysTickConfig(); // 1ms定时器.
	Delay_ms(5);
	GPIO_LED_int(); // LED初始化
	Delay_ms(5);
	SERVO_Init();
	
	MOTOR_AB_Init();
	Delay_ms(5);
	MOTOR_CD_Init();
	Delay_ms(5);

	VIN_Init(); /* ADC电压检测初始化 */
	Delay_ms(5);

	BEEP_Init();

	// 调试串口初始化
	UART1_Init(115200);
	Delay_ms(5);
	// TTL串口初始化
	UART2_Init(115200);
	Delay_ms(5);
	// USB通信端口初始化
	USART3_Init(115200);
	Delay_ms(5);
	UART4_Init(115200);
	Delay_ms(5);
	UART6_Init(115200);
	Delay_ms(5);

	ENCODER_A_Init();
	ENCODER_B_Init();
	ENCODER_C_Init();
	ENCODER_D_Init();
	setup_w25q64();

	// 6050姿态初始化
//	MPU_Init();
//	Delay_ms(5);
	
	TIM14_Int_Init(5000 - 1, 84 - 1); // 定时器时钟84M，分频系数8400，所以84M/84=1Mhz的计数频率，计数5000次为500ms
	//PID参数初始化
	PID_int();
	others_init();
	Throw_Init();
	//步进电机初始化
	Step_Motor_Init();
//	//光电管初始化
//	Phototube_Init();
//	USBH_Init(&USB_OTG_Core_dev,
//			  USB_OTG_FS_CORE_ID,
//			  &USB_Host, &HID_cb, &USR_Callbacks);
		//总线舵机初始化
	sprintf((char *)cmd_return, "{#000P%04dT%04d! #001P%04dT%04d! #002P%04dT%04d!}",
	900, time,2200, time,2000,time);
  zx_uart_send_str(cmd_return);
	// 开机提示信息
	beep_on_times(3, 100);

//弹射测试


//Close_Throw();	
//while(1)
//{
//	Time_able=1;
//	if(Ds>=420)
//	{
//		C_O_Flag=0;
//		go_motor(0,0,0,0);
//		Delay_ms(20000);
//		C_O_Flag=1;
//	}
//	else
//	{SpeedData_Handler();}
//}
while(1)
{
SpeedData_Handler();

}
//go_motor(900,900,900,900);

//}

//IMU_Throw2_flag=2;Ds_Model_flag=1;Model_OL_flag=0;Ds=500;Time_flag=6;//老人
//IMU_Throw1_flag=1;IMU_Th_clear_flag=2;Ds=290;Time_flag=4;//投射一区
//IMU_Throw2_flag =1;Ds_Model_flag_2=1;Ds=770;Time_flag=5;//投射二区
//Far_Throw();
//Push_1();
//Close_Throw();
	while (1)
	{ 
		//左转路标
		if(Ds<1000 && LF_flag==1)
		{
			C_O_Flag=0;
			State='a';
			go_motor(0,0,0,0);
			Delay_ms(2000);
		  go_motor(1200,-1200,1200,-1200);	
			Delay_ms(500);
			go_motor(900,900,900,900);			
			Delay_ms(300);
			go_motor(0,0,0,0);
//			Servo_Control(2200,2200,1833);					//机械爪右转180° 待调试
//			Delay_ms(800);
			LF_flag=2;
			Ds_Model_flag_2=2;
			C_O_Flag=1;
		}
		//右转路标
		else if(Ds<1000 && LR_flag==1)
		{
			C_O_Flag=0;
			State='b';
			go_motor(0,0,0,0);
			Delay_ms(2000);
		  go_motor(-1200,1200,-1200,1200);	
			Delay_ms(500);
			go_motor(900,900,900,900);			
			Delay_ms(300);
			go_motor(0,0,0,0);
			LR_flag=2;
			Ds_Model_flag_2=2;
			C_O_Flag=1;
		}
		//路标前停止
		else if(Ds<1000 && Ds>130 && State=='N')
		{
			C_O_Flag=0;
			State='m';
			go_motor(0,0,0,0);
			Delay_ms(6000);
			C_O_Flag=1;
		}
		//环前清零
		else if(IMU_clear_flag==1 && Mode_flag==1)
		{
				C_O_Flag=0;
				State='c';
				Time_able=0;
				go_motor(0,0,0,0);
				Delay_ms(2000);
				Ds=0;
				Mode_flag=0;							//清零，投射二区使用
				IMU_clear_flag=2;
				IMU_flag=0;
				IMU_flag1=0;
				IMU_Th_clear_flag=0;
				IMU_Throw1_flag=0;
				IMU_Throw2_flag=0;
				Time_able=1;
				C_O_Flag=1;
		}
		//左半圆环右转（入环）
		//else if(Ds>=850 && IMU_flag==1 && IMU_clear_flag==2 && Time_flag==1)
		else if(IMU_flag==1 && IMU_clear_flag==2 && Ds>=420 && Time_flag==1)
		{
			C_O_Flag=0;
			State='d';
			Time_able=0;
			Ds_Model_flag=2;
			IMU_clear_flag=3;
			go_motor(0,0,0,0);
			Delay_ms(2000);
		  go_motor(-1300,1300,-1300,1300);	
			Delay_ms(700);
			IMU_flag=2;
			go_motor(0,0,0,0);
			Ds=0;
			Time_able=1;
			C_O_Flag=1;
		}
		//右半圆环右转（出环）
		//else if(Ds>=800 && IMU_flag1==1 && Time_flag==2)
		else if(IMU_flag1==1 && Ds>=400 && Time_flag==2)
		{
			C_O_Flag=0;
			State='e';
			Time_able=0;
			go_motor(0,0,0,0);
			Delay_ms(2000);
		  go_motor(-1300,1300,-1300,1300);	
			Delay_ms(700);
			go_motor(0,0,0,0);
			Ds=0;
			IMU_flag1=2;
			IMU_Th_clear_flag=0;
			IMU_Throw1_flag=0;
			IMU_Throw2_flag=0;
			Time_able=1;
			C_O_Flag=1;
		}
		//投射一区距离积分清零
		//else if(Ds>=1000 && IMU_flag1==2 && Time_flag==3)	//DS待调试
		else if(IMU_flag1==2 && Ds>=430 && Time_flag==3)	//DS待调试
		{
			C_O_Flag=0;
			State='f';
			Time_able=0;
			go_motor(0,0,0,0);
			Delay_ms(2000);
			Ds=0;
			IMU_flag1=3;
			IMU_Th_clear_flag=2;
			IMU_Throw1_flag=0;
			IMU_Throw2_flag=0;
			Time_able=1;
			C_O_Flag=1;
		}
		//投射一区投射
		//else if(Ds>=500 && IMU_Throw1_flag==1 && IMU_Th_clear_flag==2 && Time_flag==4) //DS待调试
    else if(IMU_Throw1_flag==1 && IMU_Th_clear_flag==2 && Ds>=335 && Time_flag==4) //DS待调试
		{
			C_O_Flag=0;
			State='g';
			Time_able=0;
			go_motor(0,0,0,0);
			Delay_ms(2000);
			go_motor(-1000,-1050,-1000,-1050);
			Delay_ms(600);
			go_motor(0,0,0,0);
			Far_Throw();			//一次投射
			Delay_ms(2000);
//			go_motor(-1000,-1050,-1000,-1050);
//			Delay_ms(700);
//			go_motor(0,0,0,0);
//			Push_1();
//			Far_Throw();			//二次投射
//			Delay_ms(1000);
			IMU_Throw1_flag=2;
			IMU_Th_clear_flag=3;
			Ds_Model_flag_2=0;//右TOF使能
			Ds_Model_flag=2;	//左TOF失能
			Ds=0;
			C_O_Flag=1;
		}
		//食物区距离积分清零
		//else if(IMU_Throw1_flag ==2 && Ds_Model_flag_2==1 && Ds>150)
		else if(IMU_Throw1_flag ==2 && Ds_Model_flag_2==1&& Ds>150)
		{
			C_O_Flag=0;
			State='h';
			Time_able=0;
//			Servo_Control(2200,2200,1833);					//机械爪右转180° 待调试
//			Delay_ms(800);
			go_motor(0,0,0,0);
			Delay_ms(1000);
			Mode_flag=0;
			IMU_Throw1_flag=3;
			Ds=0;
			Time_able=1;
			C_O_Flag=1;
		}
		//投射二区投射
		//else if(IMU_Throw2_flag ==1 && Ds_Model_flag_2==1 && Ds>=1700 && Time_flag==5)
		else if(IMU_Throw2_flag ==1 && Ds_Model_flag_2==1 && Ds>=870 && Time_flag==5)
		{
			C_O_Flag=0;
			State='i';
			Time_able=0;
			go_motor(0,0,0,0);
			Delay_ms(2000);
			go_motor(-1000,-1000,-1000,-1000);
			Delay_ms(450);
			go_motor(0,0,0,0);
			Push_1();
			Close_Throw();
			Delay_ms(800);
//			go_motor(-1000,-1000,-1000,-1000);
//			Delay_ms(700);
//			go_motor(0,0,0,0);
//			Push_3();
//			Close_Throw();
//			Delay_ms(1000);
			//Servo_Control(900,2200,1833);					//机械爪左转180° 待调试
//			Delay_ms(800);
			IMU_Throw2_flag=2;
			Ds_Model_flag_2=2;
			Ds_Model_flag=0;
			Ds=0;
			Time_able=1;
			C_O_Flag=1;
		}
		//帮扶老人任务
		//else if(Ds>=1000 && IMU_Throw2_flag==2 && Ds_Model_flag==1 && Model_OL_flag==0 && Time_flag==6) //DS待调试
		else if(IMU_Throw2_flag==2 && Ds_Model_flag==1 && Model_OL_flag==0 && Ds>=640 && Time_flag==6) //DS待调试
		{
			C_O_Flag=0;
			State='j';
			Time_able=0;
			IMU_Throw2_flag=3;
			Stepper_ON();
			go_motor(0,0,0,0);
			Delay_ms(2000);
			Stepper_Motor_Run_1(5);
			Stepper_OFF();
			Delay_ms(500);
			go_motor(-1000,-1000,-1000,-1000);
			Delay_ms(400);
			go_motor(0,0,-1500,1500);
			Delay_ms(150);
			go_motor(1700,-1700,-1600,1600);
			Delay_ms(300);
			go_motor(1850,-1850,-1750,1750);
			Delay_ms(400);
			go_motor(2000,-2000,-1900,1900);
			Delay_ms(400);
//			go_motor(-1000,-1000,-1000,-1000);
//			Delay_ms(300);
			go_motor(-1500,1500,-1500,1500);
			Delay_ms(600);
			go_motor(1000,1000,1000,1000);
			Delay_ms(400);
			go_motor(0,0,0,0);
			Model_OL_flag=2;
			Time_able=1;
			C_O_Flag=1;
		}
		//else if((Ds_Model_flag==1&&Ds>=1300&&IMU_Throw2_flag==0&&Time_flag==7)||(Ds_Model_flag==1&&Ds>=1300&&IMU_Throw2_flag==1&&Time_flag==7))
		else if((Ds_Model_flag==1 && IMU_Throw2_flag==0 && Ds>=750)||(Ds_Model_flag==1 && IMU_Throw2_flag==1 && Ds>=750))
		{
			C_O_Flag=0;
			State='k';
			go_motor(0,0,0,0);
			Delay_ms(3000);
			go_motor(-900,-900,-900,-900);
			Delay_ms(300);
			Ds_Model_flag=0;
			C_O_Flag=1;
		}
		//帮扶老人左TOF标志清零
		else if(Ds_Model_flag==1 && IMU_Throw2_flag==2)
		{
			Ds_Model_flag=0;
		}
		else if(Ds_Model_flag_2==1 && Ds<=900)
		{
			Ds_Model_flag_2=0;
		}
		else if(Ds_Model_flag==1 && Ds<=1200)
		{
			Ds_Model_flag=0;
		}
		else 
		{
			SpeedData_Handler();
			ArmData_Handler();
			StepMotor_Handler();
		//	printf("A:%d,B:%d,C:%d,D:%d\n",A_num,B_num,C_num,D_num);
   	}
		
	}
}

//void duoji_test(u8 id,int lowpwm,int highpwm,int step)
//{
//	 int i;
//	 int j;
//	 //Delay_ms(1000);
//   for(i=lowpwm;i<=highpwm;i=i+step)
//	 {
//		 if(i>highpwm)
//		{
//	     i=highpwm;	
//		}
//		Delay_ms(50);
//	   duoji_doing_set(id,i,0);
//	 } 
//	 for(j=highpwm;j>=lowpwm;j=j-step)
//	 {
//		if(j<=lowpwm)
//		{
//	     j=lowpwm;	
//		}
//		Delay_ms(50);
//	  duoji_doing_set(id,j,0);
//	 }
//}
