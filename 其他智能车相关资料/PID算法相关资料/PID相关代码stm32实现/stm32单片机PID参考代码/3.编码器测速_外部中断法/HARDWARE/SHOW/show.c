
#include "show.h"

/**
  * @brief  OLED显示
  * @param  None
  * @retval None 
  */
void oled_show(void)
{
			//===============第一行=====================//
	     OLED_ShowString(1,1,"Status:");	
		if(Flag_MotorSwitch)         OLED_ShowString(1,10,"ON ");
		if(!Flag_MotorSwitch)        OLED_ShowString(1,10,"OFF ");		
	
			//===============第二行=====================//

	    OLED_ShowString(2,1,"PWM:");
		if(Flag_MotorDir&&Flag_MotorSwitch) 
		 OLED_ShowSignedNum(2,8,Target_Pwm,4);
		if(!Flag_MotorDir&&Flag_MotorSwitch) 
		 OLED_ShowSignedNum(2,8,-Target_Pwm,4);	
				//===============第三行=====================//

	    OLED_ShowString(3,1,"Speed:");	
	    OLED_ShowSignedNum(3,8,Speed,4);
					//===============第四行=====================//
	     OLED_ShowString(4,1,"Interrput");	
		//=============刷新=======================//

}



