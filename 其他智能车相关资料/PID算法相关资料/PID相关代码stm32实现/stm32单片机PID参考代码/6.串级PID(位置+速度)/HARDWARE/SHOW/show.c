
#include "show.h"

/**************************************************************************
Function: OLED display
Input   : none
Output  : none
函数功能：OLED显示
入口参数：无
返回  值：无
**************************************************************************/

void oled_show(void)
{
			//===============第一行=====================//
	     OLED_ShowString(1,1,"Status:");	
		if(Flag_MotorSwitch)         OLED_ShowString(1,10,"ON ");
		if(!Flag_MotorSwitch)        OLED_ShowString(1,10,"OFF ");		
	
			//===============第二行=====================//

	    OLED_ShowString(2,1,"PWM:");
		if(Flag_MotorDir&&Flag_MotorSwitch) 
		 OLED_ShowSignedNum(2,8,target_speed,4);
		if(!Flag_MotorDir&&Flag_MotorSwitch) 
		 OLED_ShowSignedNum(2,8,-target_speed,4);	
				//===============第三行=====================//

	    OLED_ShowString(3,1,"Speed:");	
	    OLED_ShowSignedNum(3,8,Speed,4);
		//=============刷新=======================//
			//===============第一行=====================//
	     OLED_ShowString(4,1,"pid:");
}



