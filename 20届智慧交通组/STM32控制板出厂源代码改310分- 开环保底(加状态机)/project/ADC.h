#ifndef __ADC_H
#define __ADC_H

#include "stm32f4xx.h"

/**
 * @brief 初始化ADC1通道8（PB0引脚）
 */
void ADC1_Channel8_Init(void);

/**
 * @brief 执行单次ADC采集并返回结果
 * @return ADC转换结果（0-4095）
 */
uint16_t Get_ADC1_Channel8_Value(void);

/**
 * @brief 将ADC原始值转换为电压值（单位：mV）
 * @param adcValue ADC原始值（0-4095）
 * @return 电压值（单位：mV）
 */
uint16_t Convert_ADC_To_mV(uint16_t adcValue);

#endif /* __ADC_H */