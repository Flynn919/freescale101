#include "pid.h"

/*定义一个PID结构体型的全局变量*/
PID addPID;
PID PosionPID;

/**
  * @brief  PID参数初始化
  *	@note 	无
  * @retval 无
  */
void PID_param_init()
{
	float pid_temp[3];

	/* 初始化参数(连接上位机后, 可实时修改PID参数) */
	PosionPID.target_val=3600;				
	PosionPID.output_val=0.0;
	PosionPID.Error=0.0;
	PosionPID.LastError=0.0;
	PosionPID.integral=0.0;

	PosionPID.Kp = 50;
	PosionPID.Ki = 0.5;
	PosionPID.Kd = 0.6;

	pid_temp[0] = PosionPID.Kp;
	pid_temp[1] = PosionPID.Ki;
	pid_temp[2] = PosionPID.Kd;
	set_computer_value(SEND_P_I_D_CMD, CURVES_CH3, pid_temp, 3);     // 给通道3发送位置PID值

	addPID.target_val=3600;				
	addPID.output_val=0.0;
	addPID.Error=0.0;
	addPID.LastError=0.0;
	addPID.integral=0.0;

	addPID.Kp = 50;
	addPID.Ki = 0.5;
	addPID.Kd = 0.6;

	pid_temp[0] = addPID.Kp;
	pid_temp[1] = addPID.Ki;
	pid_temp[2] = addPID.Kd;
	set_computer_value(SEND_P_I_D_CMD, CURVES_CH4, pid_temp, 3);     // 给通道4发送速度PID值
}

/**
  * @brief  设置目标值
  * @param  val		目标值
  *	@note 	无
  * @retval 无
  */
void set_PID_target(float temp_val)
{  
	PosionPID.target_val = temp_val;    // 设置当前的目标值
}

/**
  * @brief  获取目标值
  * @param  无
  *	@note 	无
  * @retval 目标值
  */
float get_pid_target(PID *pid)
{
  return pid->target_val;    // 获取当前的目标值
}

/**
  * @brief  设置比例、积分、微分系数
  * @param  p：比例系数 P
  * @param  i：积分系数 i
  * @param  d：微分系数 d
  *	@note 	无
  * @retval 无
  */
void set_PID(float p, float i, float d)
{
	PosionPID.Kp = p;    // 设置比例系数 P
	PosionPID.Ki = i;    // 设置积分系数 I
	PosionPID.Kd = d;    // 设置微分系数 D
}
/**
  * @brief  速度PID算法实现
  * @param  actual_val:实际值
  *	@note 	无
  * @retval 通过PID计算后的输出
  */
float addPID_realize(PID *pid, float actual_val)
{
	/*计算目标值与实际值的误差*/
	pid->Error = pid->target_val - actual_val;
	

	/*PID算法实现*/
	pid->output_val += pid->Kp * (pid->Error - pid-> LastError) +
	                  pid->Ki * pid->Error +
	                  pid->Kd *(pid->Error -2*pid->LastError+pid->PrevError);
	/*误差传递*/
	pid-> PrevError = pid->LastError;
	pid-> LastError = pid->Error;

	/*返回当前实际值*/
	return pid->output_val;
}

/**
  * @brief  位置PID算法实现
  * @param  actual_val:实际值
  *	@note 	无
  * @retval 通过PID计算后的输出
  */
float PosionPID_realize(PID *pid, float actual_val)
{
	/*计算目标值与实际值的误差*/
	pid->Error = pid->target_val - actual_val;
	
	/*积分项*/
	pid->integral += pid->Error;

	/*PID算法实现*/
	pid->output_val = pid->Kp * pid->Error +
	                  pid->Ki * pid->integral +
	                  pid->Kd *(pid->Error -pid->LastError);
	/*误差传递*/
	pid-> LastError = pid->Error;

	/*返回当前实际值*/
	return pid->output_val;
}


