// ############################################################
//  FILE: GPIO_int.c
//  Created on: 2021年8月14日
//  Author: lee
// ############################################################
#include "main.h"

float32_t Time_ms = 0;
float32_t Time_s = 0;//0.5s加1
int Time_flag=0;	//任务专属定时器标志
int Time_able=0;	//定时器使能标志

void SysTickConfig(void)
{
  /* Setup SysTick Timer for 1ms interrupts  */
  if (SysTick_Config(SystemCoreClock / 1000)) //  1ms
  {
    /* Capture error */
    while (1)
      ;
  }
  /* Configure the SysTick handler priority */
  NVIC_SetPriority(SysTick_IRQn, 0x0);
}

void Delay_us(uint32_t t) // Delay_us
{
  uint32_t delay_count1, delay_count2;
  for (delay_count2 = 0; delay_count2 < t; delay_count2++)
    for (delay_count1 = 0; delay_count1 < 41; delay_count1++)
      ;
}

void Delay_ms(uint32_t t) // Delay_ms
{
  uint32_t delay_count1, delay_count2;
  for (delay_count2 = 0; delay_count2 < t; delay_count2++)
    for (delay_count1 = 0; delay_count1 < 41000; delay_count1++)
      ;
}

static u32 systick_ms = 0;
u32 millis(void)
{
	return systick_ms;
}

void SysTick_Handler(void) // 1ms中断
{
  //Timer_Task_Count();
	systick_ms++;
	//任务定时器
	if(Time_able==1)
	{	
		Time_ms++;							//任务专用定时计数
		if(Time_ms==500)
		{
			Time_s+=1;
			Time_ms=0;
		}
	}
	else if(Time_able==0)
	{
		Time_s=0;
		Time_ms=0;
	}
	//任务定时器状态
	if(IMU_clear_flag==2 && Time_s>=15)
	{
		Time_flag=1;		//入环时间标志
		Time_s=0;
		Time_ms=0;
	}
	else if(IMU_flag==2 && Time_s>=14)
	{
		IMU_flag=3;
		Time_flag=2;		//出环时间标志
		Time_s=0;
		Time_ms=0;
	}
	else if(IMU_flag1==2 && Time_s>=15)
	{
		Time_flag=3;		//投射一区积分清零时间标志
		Time_s=0;
		Time_ms=0;
	}
	else if(IMU_Th_clear_flag==2 && Time_s>=10)
	{
		Time_flag=4;		//投射一区投射时间标志
		Time_s=0;
		Time_ms=0;
	}
	else if(IMU_Throw1_flag==3 && Time_s>=30)
	{
		IMU_Throw1_flag=4;
		Time_flag=5;		//投射二区投射时间标志
		Time_s=0;
		Time_ms=0;
	}
	else if(IMU_Throw2_flag==2 && Time_s>=23)
	{
		Time_flag=6;		//帮扶老人时间标志
		Time_s=0;
		Time_ms=0;
	}
//	else if((LF_flag==2 && Time_s>=28)||(LR_flag==2 && Time_s>=28))
//	{
//		Time_flag=7;		//三岔路口后防止卡顿使用的时间标志
//		Time_s=0;
//		Time_ms=0;
//		LF_flag=3;
//		LR_flag=3;
//	}
}

