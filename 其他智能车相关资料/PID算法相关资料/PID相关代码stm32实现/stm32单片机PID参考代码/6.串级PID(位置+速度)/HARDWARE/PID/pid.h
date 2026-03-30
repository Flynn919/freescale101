#ifndef __PID_H
#define	__PID_H

#include "sys.h"

#define PID_ASSISTANT_EN (1) // 1:使用PID调试助手显示波形，0：使用串口直接打印数据

typedef struct
{
	float target_val;   //目标值
	float Error;          /*第 k 次偏差 */
	float LastError;     /* Error[-1],第 k-1 次偏差 */
	float PrevError;    /* Error[-2],第 k-2 次偏差 */
	float Kp,Ki,Kd;     //比例、积分、微分系数
	float integral;     //积分值
	float output_val;   //输出值
}PID;

extern PID addPID;
extern PID PosionPID;
void  PID_param_init(void);
void  set_PID_target(float temp_val);
float get_pid_target(PID *pid);
void  set_PID(float p, float i, float d);
float addPID_realize(PID *pid, float actual_val);
float PosionPID_realize(PID *pid, float actual_val);

#endif
