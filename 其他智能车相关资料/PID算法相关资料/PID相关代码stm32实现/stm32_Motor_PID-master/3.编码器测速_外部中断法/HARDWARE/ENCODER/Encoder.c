#include "sys.h"                  // Device header



/**
  * @brief  编码器初始化,使用外部中断法
  * @param  None
  * @retval None 
  */
void Encoder_Init(void)
{
	GPIO_InitTypeDef GPIO_InitStruct;
		EXTI_InitTypeDef EXTI_InitStruct;
		NVIC_InitTypeDef NVIC_InitStruct;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB,ENABLE);

	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IPD;
	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_6 | GPIO_Pin_7;
	
	GPIO_Init(GPIOB,&GPIO_InitStruct);
	

	RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO,ENABLE);

	//设置IO口与中断线的映射关系

	GPIO_EXTILineConfig(GPIO_PortSourceGPIOB,GPIO_PinSource6);
	GPIO_EXTILineConfig(GPIO_PortSourceGPIOB,GPIO_PinSource7);
	
	//4.初始化线上中断

	EXTI_InitStruct.EXTI_Line =  EXTI_Line6 | EXTI_Line7;
	EXTI_InitStruct.EXTI_LineCmd = ENABLE;
	EXTI_InitStruct.EXTI_Mode = EXTI_Mode_Interrupt;
	EXTI_InitStruct.EXTI_Trigger = EXTI_Trigger_Rising_Falling;//跳变沿触发
	EXTI_Init(&EXTI_InitStruct);
	
	//5.配置中断分组

	NVIC_InitStruct.NVIC_IRQChannel = EXTI9_5_IRQn;
	NVIC_InitStruct.NVIC_IRQChannelCmd = ENABLE;
	NVIC_InitStruct.NVIC_IRQChannelPreemptionPriority = 1;
	NVIC_InitStruct.NVIC_IRQChannelSubPriority = 0;
	NVIC_Init(&NVIC_InitStruct);

}
/**
  * @brief  中断服务函数，采用4倍频测速
  * @param  None
  * @retval None 
  */
int Encoder_EXTI=0;
void EXTI9_5_IRQHandler(void)
{
	
	if(EXTI_GetITStatus(EXTI_Line6) != RESET)//右轮A相 PB14
	{
		EXTI_ClearITPendingBit(EXTI_Line6);  //清除LINE上的中断标志位
		if(PBin(6)==0)   //这里判断检测到的是否是下降沿
		{
			if(PBin(7)==0)   Encoder_EXTI++;//B相的电平如果是低，电机就是正转加1
			else             Encoder_EXTI--;//否则就是反转减1
		}
		else                  //上升沿
		{ 
			if(PBin(7)==1)  Encoder_EXTI++; //B相电平如果为高，电机就是正转加1
			else             Encoder_EXTI--;//否则就是反转减1
		}
	}
	
	if(EXTI_GetITStatus(EXTI_Line7) != RESET)//右轮B相 PB15
	{
		EXTI_ClearITPendingBit(EXTI_Line7);  //清除LINE上的中断标志位
		if(PBin(7)==0)   //这里判断检测到的是否是下降沿
		{
			if(PBin(6)==1)   Encoder_EXTI++;//A相的电平如果是高，电机就是正转加1
			else             Encoder_EXTI--;//否则就是反转减1
		}
		else                  //上升沿
		{ 
			if(PBin(6)==0)  Encoder_EXTI++; //A相电平如果为低，电机就是正转加1
			else             Encoder_EXTI--;//否则就是反转减1
		}
	}
	
}
/**
  * @brief  获取编码器速度
  * @param  None
  * @retval None 
  */
int16_t Encoder_Get(void)
{
	int16_t Temp;
	Temp = Encoder_EXTI;
	Encoder_EXTI =0;
	return Temp;
}



