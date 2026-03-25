/**
* @file main.c
* @brief 主程序
*OLED_SCL-PB8，OLED_SDA：PB9
*按键K1-PC9，按键K2-PC8
*TB6612_PWM-PA11，方向——PAB12,PB13
* @version V1.0
* @author --
* @date 2023年5月
*/
#include "sys.h"

u8 Flag_MotorDir=1;//电机方向旋转标志位
u8 Flag_MotorSwitch=0;//0停止，1开启
int16_t Target_Pwm =3600;//占空比50%   0-7200
int16_t Motor_Pwm =0;

 int main(void)
 {	
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);// 设置中断优先级分组2
    delay_init();    //延时函数初始化
    Motor_PWM_Init(7200-1,0);   //初始化pwm输出 72000 000 / 72000 = 10 000 10kHz
    KEY_Init(); //按键初始化
	OLED_Init();
	while(1)
	{

		if(click_N_Double(10)==1)
		{
			Flag_MotorDir=!Flag_MotorDir;//短按一下K1，电机正反转
			
		}
		if(click()==1)
		{
	
			Flag_MotorSwitch=!Flag_MotorSwitch;//短按一下K2，电机启停
		}		
	   		if(!Flag_MotorSwitch)        	
			Set_Pwm(0);


		if(Flag_MotorDir&&Flag_MotorSwitch) 
			Set_Pwm(Target_Pwm);
		if(!Flag_MotorDir&&Flag_MotorSwitch) 
			Set_Pwm(-Target_Pwm);       	
	    oled_show();
		
	}
 }



