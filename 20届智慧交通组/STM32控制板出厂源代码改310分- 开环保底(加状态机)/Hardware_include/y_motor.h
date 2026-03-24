/* Define to prevent recursive inclusion -------------------------------------*/
#ifndef __Y_MOTOR_H
#define __Y_MOTOR_H

/* Includes ------------------------------------------------------------------*/
#include "stm32f4xx.h"
#include "main.h"

typedef struct 
{
    float SumError;  //误差累积

    float Kp;      //比例系数
    float Ki;      //积分系数
    float Kd;      //微分系数

    float LastError;  //上一次误差
    float LLastError; //上上次误差
		float iIncpid; //增量累积
		float errormax;//误差上限
		float errormin;//误差下限
	
		float Imax;   //积分上限
	
}PID;

//结构体变量申明
extern PID A_SpeedPID;
extern PID B_SpeedPID;
extern PID C_SpeedPID;
extern PID D_SpeedPID;

extern int Z_step;
extern int Y_step;

//函数声明
void IncPIDInit(PID *sptr);
float IncPIDCalc(PID *sptr, float Setpoint,float Turepoint);

//电机PID参数初始化函数
void PID_int(void);

void MOTOR_A_SetSpeed(int16_t speed);   //电机A控制
void MOTOR_B_SetSpeed(int16_t speed);   //电机B控制

void MOTOR_C_SetSpeed(int16_t speed);   //电机C控制
void MOTOR_D_SetSpeed(int16_t speed);   //电机D控制

void Stepper_Motor_Run_1(int32_t num);  //步进电机A控制
void Stepper_Motor_Run_2(int32_t num);	//步进电机B控制

void MOTOR_A_SetSpeed_Close(float speed,float SpeedA);   //电机A控制
void MOTOR_B_SetSpeed_Close(float speed,float SpeedA);   //电机B控制

void MOTOR_C_SetSpeed_Close(float speed,float SpeedA);   //电机C控制
void MOTOR_D_SetSpeed_Close(float speed,float SpeedA);   //电机D控制

void Stepper_ON(void);											//步进电机使能
void Stepper_OFF(void);											//步进电机失能
#endif

/******************* (C) 版权 2022 XTARK **************************************/
