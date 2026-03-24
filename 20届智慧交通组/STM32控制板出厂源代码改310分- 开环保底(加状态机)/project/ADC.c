#include "stm32f4xx.h"

/**
 * 初始化ADC1通道8（PB0引脚）
 */
void ADC1_Channel8_Init(void) {
    ADC_InitTypeDef ADC_InitStructure;
    GPIO_InitTypeDef GPIO_InitStructure;
    ADC_CommonInitTypeDef ADC_CommonInitStructure;

    // 使能GPIOB和ADC1时钟
    RCC_AHB1PeriphClockCmd(RCC_AHB1Periph_GPIOB, ENABLE);
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_ADC1, ENABLE);

    // 配置PB0为模拟输入
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_0;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AN;      // 模拟输入模式
    GPIO_InitStructure.GPIO_PuPd = GPIO_PuPd_NOPULL;  // 无上下拉
    GPIO_Init(GPIOB, &GPIO_InitStructure);

    // 配置ADC通用参数
    ADC_CommonInitStructure.ADC_Mode = ADC_Mode_Independent;  // 独立模式
    ADC_CommonInitStructure.ADC_Prescaler = ADC_Prescaler_Div2;  // ADC时钟 = APB2/2 = 42MHz
    ADC_CommonInitStructure.ADC_DMAAccessMode = ADC_DMAAccessMode_Disabled;  // 禁用DMA
    ADC_CommonInitStructure.ADC_TwoSamplingDelay = ADC_TwoSamplingDelay_5Cycles;  // 采样间隔
    ADC_CommonInit(&ADC_CommonInitStructure);

    // 配置ADC1
    ADC_InitStructure.ADC_Resolution = ADC_Resolution_12b;  // 12位分辨率
    ADC_InitStructure.ADC_ScanConvMode = DISABLE;  // 单通道模式
    ADC_InitStructure.ADC_ContinuousConvMode = DISABLE;  // 单次转换模式
    ADC_InitStructure.ADC_ExternalTrigConvEdge = ADC_ExternalTrigConvEdge_None;  // 软件触发
    ADC_InitStructure.ADC_DataAlign = ADC_DataAlign_Right;  // 右对齐
    ADC_InitStructure.ADC_NbrOfConversion = 1;  // 转换通道数
    ADC_Init(ADC1, &ADC_InitStructure);

    // 配置ADC1通道8（对应PB0）
    ADC_RegularChannelConfig(ADC1, ADC_Channel_8, 1, ADC_SampleTime_480Cycles);

    // 使能ADC1
    ADC_Cmd(ADC1, ENABLE);
}

/**
 * 执行单次ADC采集并返回结果
 * @return ADC转换结果（0-4095）
 */
uint16_t Get_ADC1_Channel8_Value(void) {
    // 启动转换
    ADC_SoftwareStartConv(ADC1);
    
    // 等待转换完成
    while(!ADC_GetFlagStatus(ADC1, ADC_FLAG_EOC));
    
    // 返回ADC值
    return ADC_GetConversionValue(ADC1);
}

/**
 * 将ADC原始值转换为电压值（单位：mV）
 * @param adcValue ADC原始值（0-4095）
 * @return 电压值（单位：mV）
 */
uint16_t Convert_ADC_To_mV(uint16_t adcValue) {
    // Vref+默认连接到3.3V
    return (adcValue * 3300) / 4095;
}