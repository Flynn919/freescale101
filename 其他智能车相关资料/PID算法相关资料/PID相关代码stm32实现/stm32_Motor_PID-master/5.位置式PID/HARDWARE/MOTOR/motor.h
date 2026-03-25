
#ifndef __MOTOR_H
#define __MOTOR_H

#include <sys.h>	 
#define PWMB   TIM1->CCR4  //PA11
#define BIN1   PBout(12)
#define BIN2   PBout(13)

void Motor_PWM_Init(u16 arr,u16 psc);

#endif
