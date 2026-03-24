
#ifndef __UART6_H
#define __UART6_H

/* Includes ------------------------------------------------------------------*/
#include "stm32f4xx.h"

#include "y_global.h"

void UART6_Init(uint32_t baud); // UART 调试串口初始化
void uart6_send_str(u8 *s);
void uart6_send_byte(u8 dat);
extern char Serial_RxPacket[];
extern uint8_t Serial_RxFlag;
extern char Serial_RxPacket1[];
extern char Serial_RxPacket2[];
extern uint8_t Serial_RxFlag1;
extern uint8_t Serial_RxFlag2;
extern int LF_flag;										//左路牌标志																		L
extern int LR_flag;										//右路牌标志																		R
extern int IMU_clear_flag;						//环前距离积分清零标志													V
extern int IMU_flag;									//入环航向角标志																E
extern int IMU_flag1;									//出环航向角标志																F
extern int IMU_Th_clear_flag;					//投射一区路程积分清零标志											H
extern int IMU_Throw1_flag;						//投射一区航向角标志														T
extern int Model_food_flag;						//食材区标志																		M
extern int IMU_Throw2_flag;						//投射二区航向角标志														G
extern int Mode_flag;									//普通任务（已放弃）标志												U
extern int Model_OL_flag;							//帮扶老人任务标志															O
extern int Count_flag;								//上位机左圆环计时标志													Q							
#endif

/******************* (C) 版权 2022 XTARK **************************************/
