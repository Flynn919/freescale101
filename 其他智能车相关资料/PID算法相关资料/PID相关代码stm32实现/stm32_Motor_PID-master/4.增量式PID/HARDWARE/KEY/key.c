/**
* @file key.c
* @brief 按键相关函数配置
* @version V1.0
* @author --
* @date 2023年5月
*/
#include "key.h"

/**
  * @brief  按键初始化
  * @param None
  * @retval None
  */
void KEY_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStructure;
  RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC, ENABLE); //使能PC端口时钟
  GPIO_InitStructure.GPIO_Pin = GPIO_Pin_9| GPIO_Pin_8;	            //端口配置
  GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;         //上拉输入
  GPIO_Init(GPIOC, &GPIO_InitStructure);					      //根据设定参数初始化GPIOC 
} 

/**
  * @brief  按键扫描
  * @param time : 双击等待时间
  * @retval 0：无动作
  * @retval 1：单击
  * @retval 2：双击
  */
u8 click_N_Double (u8 time)
{
	static	u8 flag_key,count_key,double_key;	
	static	u16 count_single,Forever_count;
	if(KEY0==0)  Forever_count++;   //长按标志位未置1
	else        Forever_count=0;
	if(KEY0==0&&flag_key==0)		flag_key=1;	//第一次按下
	if(count_key==0)
	{
			if(flag_key==1) 
			{
				double_key++;
				count_key=1;			//标记按下一次
			}
			if(double_key==2) 
			{										//按下两次
				double_key=0;
				count_single=0;
				return 2;					//双击执行的指令
			}
	}
	if(KEY0==1)			flag_key=0,count_key=0;
	
	if(double_key==1)
	{
		count_single++;
		if(count_single>time&&Forever_count<time)
		{
			double_key=0;
			count_single=0;	//超时不标记为双击
		return 1;//单击执行的指令
		}
		if(Forever_count>time)
		{
			double_key=0;
			count_single=0;	
		}
	}	
	return 0;
}

/**
  * @brief  短按检测
  * @param None
  * @retval 0：无动作
  * @retval 1：按键按下
  */
u8 click(void)
{
	static u8 flag_key=1;//按键按松开标志
	if(flag_key&&KEY1==0) //检测到按键按下
	{
		flag_key=0;
		return 1;	//按键按下
	}
	else if(KEY1==1)	flag_key=1;
	return 0;//无按键按下
}

/**
  * @brief  长按检测
  * @param None
  * @retval 0：无动作
  * @retval 1：长按2s
  */
u8 Long_Press(void)
{
		static u16 Long_Press_count,Long_Press;
	  if(Long_Press==0&&KEY1==0)  Long_Press_count++;   //长按标志位未置1
    else   Long_Press_count=0; 
		if(Long_Press_count>200)		//10ms扫描一次
	  {
			Long_Press=1;	
			Long_Press_count=0;
			return 1;
		}				
		if(Long_Press==1)     //长按标志位置1
		{
			Long_Press=0;
		}
		return 0;
}
