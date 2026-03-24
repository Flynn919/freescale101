#include "uart4.h"

float Ds_Model_2=0;
int DS_count_2=0;
int Ds_Model_flag_2=0;

/**
 * @简  述  UART   串口初始化
 * @参  数  baud： 波特率设置
 * @返回值	 无
 */

// 用户接口，也可直接接树莓派的GPIO
void UART4_Init(uint32_t baud)
{

	GPIO_InitTypeDef GPIO_InitStructure;
	USART_InitTypeDef USART_InitStructure;
	NVIC_InitTypeDef NVIC_InitStructure;

	/* 串口USART配置 */
	RCC_AHB1PeriphClockCmd(RCC_AHB1Periph_GPIOC, ENABLE);
	RCC_APB1PeriphClockCmd(RCC_APB1Periph_UART4, ENABLE);

	// USART对应引脚复用映射
	GPIO_PinAFConfig(GPIOC, GPIO_PinSource10, GPIO_AF_UART4);
	GPIO_PinAFConfig(GPIOC, GPIO_PinSource11, GPIO_AF_UART4);

	// USART 端口配置
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10 | GPIO_Pin_11;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_InitStructure.GPIO_OType = GPIO_OType_PP;
	GPIO_InitStructure.GPIO_PuPd = GPIO_PuPd_UP;
	GPIO_Init(GPIOC, &GPIO_InitStructure);

	// USART参数配置
	USART_InitStructure.USART_BaudRate = baud; // 波特率
	USART_InitStructure.USART_WordLength = USART_WordLength_8b;
	USART_InitStructure.USART_StopBits = USART_StopBits_1;
	USART_InitStructure.USART_Parity = USART_Parity_No;
	USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
	USART_InitStructure.USART_Mode = USART_Mode_Rx | USART_Mode_Tx;
	USART_Init(UART4, &USART_InitStructure);

	// USART使能
	USART_Cmd(UART4, ENABLE);

	// 开启串口接收中断
	USART_ITConfig(UART4, USART_IT_RXNE, ENABLE); // 开启相关中断

	// UART4 NVIC 配置
	NVIC_InitStructure.NVIC_IRQChannel = UART4_IRQn;		  // 串口1中断通道
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1; // 抢占优先级
	NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;		  // 子优先级
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;			  // IRQ通道使能
	NVIC_Init(&NVIC_InitStructure);							  // 根据指定的参数初始化VIC寄存器
}

/***********************************************
	功能介绍：	串口1发送字节
	函数参数：	dat 发送的字节
	返回值：		无
 ***********************************************/
void uart4_send_byte(u8 dat)
{
	USART_SendData(UART4, dat);
	while (USART_GetFlagStatus(UART4, USART_FLAG_TXE) == RESET)
		;
}

/***********************************************
	功能介绍：	串口1发送字符串
	函数参数：	*s 发送的字符串
	返回值：		无
 ***********************************************/
void uart4_send_str(u8 *s)
{
	while (*s)
	{
		uart4_send_byte(*s++);
	}
}

/**
 * @简  述  UART 串口中断服务函数
 * @参  数  无
 * @返回值  无
 */
void UART4_IRQHandler(void)
{
	if (USART_GetFlagStatus(UART4, USART_IT_RXNE) == SET)
	{
		USART_ClearITPendingBit(UART4, USART_IT_RXNE);
		Ds_Model_2 = USART_ReceiveData(UART4);
	   
	if (Ds_Model_2 < 0.05f&&Ds_Model_2 < 0.001f)
	{
			DS_count_2 += 1;
			if (DS_count_2 >= 4 && Ds_Model_flag_2==0 ) 
			{
					Ds_Model_flag_2 = 1;
					//printf("%d\n",Ds_Model_flag_2);
				  //Delay_ms(200);
			}
	} 
	else 
		{
			//beep_on_times(3, 100);
			DS_count_2 = 0;
			//printf("%d\n",Ds_Model_flag_2);
		}
		//printf("%d\n",Ds_Model_flag_2);
	}
}
