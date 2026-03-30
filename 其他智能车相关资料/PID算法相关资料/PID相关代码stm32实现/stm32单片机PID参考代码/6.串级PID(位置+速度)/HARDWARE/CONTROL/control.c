
#include "control.h"	
#include "protocol.h"

int16_t Encoder_Speed =0;
int16_t Position =0;
int16_t Speed;//实际速度

/**
 * @brief   接收的数据处理
 * @param   None
 * @return  None
 */
void MotorControl(void)
{
	Encoder_Speed = Encoder_Get();//1.获取编码器当前数值
	Position+=Encoder_Speed;    //2.速度积分得到位置
	Speed=PosionPID_realize(&PosionPID,Position);//3.输入位置式PID计算
	Speed=addPID_realize(&addPID,Speed);//4.输入速度式PID计算
	Set_Pwm(Speed);  //5.PWM输出给电机
	set_computer_value(SEND_FACT_CMD, CURVES_CH2, &Encoder_Speed, 1);   /*6.给上位机通道2发送实际的电机速度值*/
}

/**
 * @brief   接收的数据处理
 * @param   None
 * @return  None
 */
void receiving_process(void)
{
	uint8_t frame_data[128];         // 要能放下最长的帧
	uint16_t frame_len = 0;          // 帧长度
	uint8_t cmd_type = CMD_NONE;     // 命令类型

		/*解析指令类型*/
		cmd_type = protocol_frame_parse(frame_data, &frame_len);
		
		switch (cmd_type)
		{
			/*空指令*/
			case CMD_NONE:
			{
				break;
			}

			/***************设置PID***************/
			case SET_P_I_D_CMD:
			{
				/* 接收的4bytes的float型的PID数据合成为一个字 */
				uint32_t temp0 = COMPOUND_32BIT(&frame_data[13]);
				uint32_t temp1 = COMPOUND_32BIT(&frame_data[17]);
				uint32_t temp2 = COMPOUND_32BIT(&frame_data[21]);

				/*uint32_t强制转换为float*/
				float p_temp, i_temp, d_temp;
				p_temp = *(float *)&temp0;
				i_temp = *(float *)&temp1;
				d_temp = *(float *)&temp2;
				
                /*设置PID*/
				set_PID(p_temp, i_temp, d_temp);   
			}
			break;

			/**************设置目标值***************/
			case SET_TARGET_CMD:
			{
				/* 接收的4bytes的int型的数据合成为一个字 */
				int actual_temp = COMPOUND_32BIT(&frame_data[13]);  
				
				/*设置目标值*/
				set_PID_target((float)actual_temp);    
			}
			break;
			
			/******************启动*****************/
			case START_CMD:
			{
				/*开启pid运算*/
				TIM_Cmd(TIM2,ENABLE); //使能定时器7
			}
			break;

			/******************停止*****************/
			case STOP_CMD:
			{
				/*停止pid运算*/
				Set_Pwm(0);
				TIM_Cmd(TIM2,DISABLE); //关闭定时器
			}
			break;

			case RESET_CMD:
			{
				NVIC_SystemReset();          // 复位系统
			}
			break;
            /*
			case SET_PERIOD_CMD:
			{
			uint32_t temp = COMPOUND_32BIT(&frame_data[13]);     // 周期数
			SET_BASIC_TIM_PERIOD(temp);                             // 设置定时器周期1~1000ms
			}
			break;
			*/
		}

}

/**
  * @brief  电机输出控制
  * @param  mode：电机控制方向
  * @param  pwm: 占空比 0-100
  * @retval None  
  */
void Set_Pwm(int motor_pwm)
{
  if(motor_pwm>0)
  {
	  BIN1=1;
      BIN2=0; //正转
  }
	 
    else if(motor_pwm<0)
	{
		BIN1=0;
		BIN2=1; //反转
	}		
	else  //停止
	{
		BIN1=0;
		BIN2=0; 
	}
	PWMB=myabs(motor_pwm);
	TIM_SetCompare4(TIM1, PWMB);
}

/**
  * @brief  绝对值转换
  * @param  a：输入要转换的数值
  * @retval temp ：返回的绝对值 
  */
int myabs(int a)
{ 		   
	int temp;
	if(a<0)  temp=-a;  
	else temp=a;
	return temp;
}




