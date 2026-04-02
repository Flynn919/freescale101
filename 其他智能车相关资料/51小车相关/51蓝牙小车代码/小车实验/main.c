#include <REGX52.H>

sbit ENA = P2 ^ 5;
sbit IN1 = P2 ^ 4;
sbit IN2 = P2 ^ 3;
sbit IN3 = P2 ^ 2;
sbit IN4 = P2 ^ 1;
sbit ENB = P2 ^ 0;
sbit sensor1=P1^2;
sbit snesor2=p1^3;
sbit snesor2=p1^4;
sbit snesor2=p1^5;


unsigned char PWMA, PWMB;
unsigned char command = 0x00;



//电机控制模块
void Timer0Init(void)
{
	TMOD |= 0x01;
	TL0 = (65536 - 100) % 256;
	TH0 = (65536 - 100) / 256;
	TR0 = 1;
	ET0 = 1;
	EA = 1;
}
void T0isp() interrupt 1
{
	unsigned char i, j;
	TL0 = (65536 - 200) % 256;
	TH0 = (65536 - 200) / 256;
	i++;
	j++;
	if (i < PWMA)
	{
		ENA = 1;
	}
	else
	{
		ENA = 0;
		if (i >= 100)
		{
			i = 0;
		}
	}
	
	
	if (j < PWMB)
	{
		ENB = 1;
	}
	else
	{
		ENB = 0;
		if (j >= 100)
		{
			j = 0;
		}
	}
	
	
}
void straight()	//PWM 90
{
	IN1 = 1;
	IN2 = 0;
	PWMA = 80;
	IN3 = 1;
	IN4 = 0;
	PWMB = 80;
}
void turnleft() //PWM 60
{
	IN1 = 0;
	IN2 = 1;
	PWMA = 60;
	IN3 = 1;
	IN4 = 0;
	PWMB = 60;
}
void turnright()	//PWM 60
{
	IN1 = 1;
	IN2 = 0;
	PWMA = 60;
	IN3 = 0;
	IN4 = 1;
	PWMB = 60;
}
void stop()	//PWM 0
{
	IN1 = 0;
	IN2 = 0;
	PWMA = 0;
	IN3 = 0;
	IN4 = 0;
	PWMB = 0;
}
void back()
{

	IN1 = 0;
	IN2 = 1;
	IN3 = 0;
	IN4 = 1;
	PWMA = 80;
	PWMB = 80;

}
//蓝牙设置模块
void Bluetooth_Init(void)
{
	TMOD = 0X20;//设置定时器T1-工作方式2
	TH1 = 0XFD;//存初值
	TL1 = 0XFD;//计数器

	PCON = 0X00;//波特率倍增率为0
	SCON = 0X50;//串口接收数据

	EA = 1;//开启总中断允许位
	ES = 1;//打开中断接收-蓝牙发送数据接收
	TR1 = 1;//开启定时器
}



void Bluetooth_Send(unsigned char dat)
{
	EA = 0;//关闭中断
	TI = 0;//清发送完毕中断请求标志位
	SBUF = dat;//发送
	while (TI == 0);
	EA = 1;//允许串口中断
	TI = 0;//清发送完毕中断请求标志位
}
//中断回调函数
void Uart() interrupt 4
{
	if (RI)//接收中断标准位-接受完一帧字符后RI=1
	{
		command = SBUF;
		RI = 0;//清除接收中断标志位
	}
}
//主函数
void main()
{
	stop();
	//Bluetooth_Init();
	Timer0Init();
	while (1)
	{
		
		switch (command)
		{
		case 1:straight();
			break;
		case 2:turnleft();
			
			break;
		case 3:turnright();
			
			break;
		case 4:stop();
			
			break;
		case 5:back();
			
			break;
		case 6:
			PWMA-=10;
			PWMB-=10;
			command = 0x00;
			break;
		case 7:
			PWMA+=10;
			PWMB+=10;
			command = 0x00;
			break;

		}


	}
}