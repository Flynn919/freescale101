#include "uart6.h"

char Serial_RxPacket[100];				//"@MSG\r\n"
char Serial_RxPacket1[100];
char Serial_RxPacket2[100];
uint8_t Serial_RxFlag;
uint8_t Serial_RxFlag1;
uint8_t Serial_RxFlag2;
int LF_flag=0;										//左路牌标志																		L
int LR_flag=0;										//右路牌标志																		R
int IMU_clear_flag=0;							//环前距离积分清零标志													V
int IMU_flag=0;										//入环航向角标志																E
int IMU_flag1=0;									//出环航向角标志																F
int IMU_Th_clear_flag=0;					//投射一区路程积分清零标志											H
int IMU_Throw1_flag=0;						//投射一区航向角标志														T
int Model_food_flag=0;						//食材区标志																		M
int IMU_Throw2_flag=0;						//投射二区航向角标志														G
int Mode_flag=0;									//普通任务（已放弃）标志												U
int Model_OL_flag=0;							//帮扶老人任务标志															O
int Count_flag=0;									//上位机（左）圆环计时标志											Q
#define UART_BUF_SIZE 1024

/**
 * @简  述  UART   串口初始化
 * @参  数  baud： 波特率设置
 * @返回值	 无
 */

// 用户接口，也可直接接树莓派的GPIO
void UART6_Init(uint32_t baud)
{

	GPIO_InitTypeDef GPIO_InitStructure;
	USART_InitTypeDef USART_InitStructure;
	NVIC_InitTypeDef NVIC_InitStructure;

	/* 串口USART配置 */
	RCC_AHB1PeriphClockCmd(RCC_AHB1Periph_GPIOC, ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART6, ENABLE);

	// USART对应引脚复用映射
	GPIO_PinAFConfig(GPIOC, GPIO_PinSource6, GPIO_AF_USART6);
	GPIO_PinAFConfig(GPIOC, GPIO_PinSource7, GPIO_AF_USART6);

	// USART 端口配置
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_6 | GPIO_Pin_7;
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
	USART_Init(USART6, &USART_InitStructure);

	// USART使能
	USART_Cmd(USART6, ENABLE);

	// 开启串口接收中断
	USART_ITConfig(USART6, USART_IT_RXNE, ENABLE); // 开启相关中断

	// USART6 NVIC 配置
	NVIC_InitStructure.NVIC_IRQChannel = USART6_IRQn;		  // 串口1中断通道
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
void uart6_send_byte(u8 dat)
{
	USART_SendData(USART6, dat);
	while (USART_GetFlagStatus(USART6, USART_FLAG_TXE) == RESET)
		;
}

/***********************************************
	功能介绍：	串口1发送字符串
	函数参数：	*s 发送的字符串
	返回值：		无
 ***********************************************/
void uart6_send_str(u8 *s)
{
	while (*s)
	{
		uart6_send_byte(*s++);
	}
}

/* QSA */
/**
 * @简  述  DBUART 串口中断服务函数
 * @参  数  无
 * @返回值  无
 */
void USART6_IRQHandler(void)
{
		static uint8_t RxState = 0;
		static uint8_t pRxPacket = 0;
		static uint8_t RxState1 = 0;
		static uint8_t pRxPacket1 = 0;
		static uint8_t RxState2 = 0;
		static uint8_t pRxPacket2 = 0;
	if (USART_GetFlagStatus(USART6, USART_IT_RXNE) == SET)
	{
		
			uint8_t RxData = USART_ReceiveData(USART6);
			if(RxData=='E'&& IMU_flag==0)
			{
				IMU_flag=1;
			}
			else if(RxData=='F'&& IMU_flag1==0)
			{
				IMU_flag1=1;
			}
			else if(RxData=='H'&& IMU_Th_clear_flag==0)
			{
				IMU_Th_clear_flag=1;
			}
			else if(RxData=='L'&& LF_flag==0)
			{
				LF_flag=1;
			}
			else if(RxData=='R'&& LR_flag==0)
			{
				LR_flag=1;
			}
			else if(RxData=='V'&& IMU_clear_flag==0)
			{
				IMU_clear_flag=1;
			}
			else if(RxData=='U'&& Mode_flag==0)
			{
				Mode_flag=1;
			}
			else if(RxData=='T'&& IMU_Throw1_flag==0)
			{
				IMU_Throw1_flag=1;
			}
			else if(RxData=='M'&& Model_food_flag==0)
			{
				Model_food_flag=1;
			}
			else if(RxData=='G'&& IMU_Throw2_flag==0)
			{
				IMU_Throw2_flag=1;
			}
			else if(RxData=='O'&& Model_OL_flag==0)
			{
				Model_OL_flag=1;
			}
			else if(RxData=='Q'&& Count_flag==0)
			{
				Count_flag=1;
			}
			//步进电机控制数据包,格式：！A xxxx B xxxx  #$						A,B:步进电机编号；X:步进电机圈数,正数正转，负数反转
			if(RxState==0)
			{
			   if(RxData=='!'&&Serial_RxFlag==0)
				 {
					 RxState  = 1;
					 RxState1 = 0;
					 RxState2 = 0;
				   pRxPacket = 0;
				 }
			}
			else if(RxState == 1)
			{
					if (RxData == '#')
					{
							RxState = 2;
					}
					else
					{
							Serial_RxPacket[pRxPacket] = RxData;
							pRxPacket ++;
					}
			}
	    else if (RxState == 2)
			{
				if (RxData == '$')
				{
					RxState = 0;
					Serial_RxPacket[pRxPacket] = '\0';
					Serial_RxFlag = 1;
				}
			}
			//总线舵机控制数据包，格式：> E T x F T x G T x #<						E,F,G：舵机编号；x：舵机执行目标
			if(RxState1==0)
			{
			   if(RxData=='>'&&Serial_RxFlag1==0)
				 {
					 RxState  = 0;
					 RxState1 = 1;
					 RxState2 = 0;
				   pRxPacket1 = 0;
				 }
			}
			else if(RxState1 == 1)
			{
					if (RxData == '#')
					{
							RxState1 = 2;
					}
					else
					{
							Serial_RxPacket1[pRxPacket1] = RxData;
							pRxPacket1 ++;
					}
			}
	    else if (RxState1 == 2)
			{
				if (RxData == '<')
				{
					RxState1 = 0;
					Serial_RxPacket1[pRxPacket1] = '\0';
					Serial_RxFlag1 = 1;
				}
			}
			if(RxData == 'm')
			{
				USART_SendData(USART6,State);
			}
					//麦轮电机控制数据包,格式:@ A X B X &%						A,B，C,D:麦轮电机编号；X:麦轮电机速度,正数正转，负数反转
			if (RxState2 == 0)
			{
				if (RxData == '@' && Serial_RxFlag2 == 0)
				{
				  RxState  = 0;
					RxState1 = 0;
					RxState2 = 1;
					pRxPacket2 = 0;

				}
			}
			 else if (RxState2 == 1)
			{
				if (RxData == '&')
				{
						RxState2 = 2;
				}
				else
				{
						Serial_RxPacket2[pRxPacket2] = RxData;
						pRxPacket2 ++;
				}
			}
			 else if (RxState2 == 2)
			{
				if (RxData == '%')
				{
					RxState2 = 0;
					Serial_RxPacket2[pRxPacket2] = '\0';
					Serial_RxFlag2 = 1;
					
					//USART_SendData(USART6, 'w');
					//USART_SendData(USART6,State);
				}
			}
		}
		USART_ClearITPendingBit(USART6, USART_IT_RXNE);
	}
///**************************串口打印相关函数重定义********************************/
///**
// * @简  述  重定义putc函数（USART1）
// */
//int fputc(int ch, FILE *f)
//{
//	/* Place your implementation of fputc here */
//	/* e.g. write a character to the USART */
//	USART_SendData(USART6, (uint8_t)ch);

//	/* Loop until the end of transmission */
//	while (USART_GetFlagStatus(USART6, USART_FLAG_TC) == RESET)
//	{
//	}

//	return ch;
//}

///**
// * @简  述  重定义getc函数（USART1）
// */
//int fgetc(FILE *f)
//{
//	/* 等待串口1输入数据 */
//	while (USART_GetFlagStatus(USART6, USART_FLAG_RXNE) == RESET)
//	{
//	}

//	return (int)USART_ReceiveData(USART6);
//}

/******************* (C) 版权 2022 XTARK **************************************/
