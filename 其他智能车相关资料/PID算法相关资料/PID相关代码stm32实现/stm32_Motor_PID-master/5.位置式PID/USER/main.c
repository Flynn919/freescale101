
/**
* @file main.c
* @brief 主程序
* @version V1.0
* @author --
* @date 2023年5月
*/
#include "sys.h"

u8 Flag_MotorDir=1;//0停止，1开启
u8 Flag_MotorSwitch=0;//0停止，1开启
int32_t target_speed = 0;

 int main(void)
 {	

	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);// 设置中断优先级分组2
    delay_init();    //延时函数初始化
    Motor_PWM_Init(7200-1,0);   //初始化pwm输出 72000 000 / 72000 = 10 000 10kHz
    KEY_Init(); //按键初始化
	OLED_Init();
	Encoder_Init();
	Timer_Init(10000-1,7200-1); 
	protocol_init();/*协议数据解析初始化*/
	uart_init(115200); //串口1 上位机通信 PID调参数  
	PID_param_init();/* PID 参数初始化 */
	 
	/*初始化时，上发stop，同步上位机的启动按钮状态*/
	set_computer_value(SEND_STOP_CMD, CURVES_CH1, NULL, 0);  

	/*获取默认的目标值*/
	target_speed = (int32_t)get_pid_target(&PosionPID);
	/*给通道1发送目标值*/
	set_computer_value(SEND_TARGET_CMD, CURVES_CH1, &target_speed, 1);  
	
 
	while(1)
	{

		if(click()==1)
		{	
			Flag_MotorSwitch=!Flag_MotorSwitch;//短按一下，电机启停
		}
		switch(click_N_Double(10))
		{
			case 1: PosionPID.target_val+=10;break;//短按一下K1，目标位置+10
			case 2: PosionPID.target_val-=10;break;//短按一下K1，目标位置-10				
		}
		
	   	if(!Flag_MotorSwitch)  
		{
			Set_Pwm(0);
			TIM_Cmd(TIM2,DISABLE); //使能定时器2
		}				
			
		if(Flag_MotorSwitch)
		{
			TIM_Cmd(TIM2,ENABLE); //使能定时器2
			receiving_process();			
		}			
	    oled_show();
		
	}
 }



