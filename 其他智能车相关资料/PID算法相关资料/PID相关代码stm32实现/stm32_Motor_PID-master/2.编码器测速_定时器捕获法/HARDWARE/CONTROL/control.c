
#include "control.h"	



/**
  * @brief  电机输出控制
  * @param  mode：电机控制方向
  * @param  pwm: 占空比 0-100
  * @retval None  
  */
void Set_Pwm(int motor_pwm)
{
  if(motor_pwm>0)
  {
	  BIN1=1;
      BIN2=0; //前进 
  }
	 
 if(motor_pwm<0)
	{
		BIN1=0;
		BIN2=1; //后退
	}		
//	else  if(motor_pwm==0)//停止
//	{
//		BIN1=0;
//		BIN2=0; 
//	}
	PWMB=myabs(motor_pwm);
	TIM_SetCompare4(TIM1, PWMB);
}


/**
  * @brief  绝对值转换
  * @param  a：输入要转换的数值
  * @retval temp ：返回的绝对值 
  */
int myabs(int a)
{ 		   
	int temp;
	if(a<0)  temp=-a;  
	else temp=a;
	return temp;
}




