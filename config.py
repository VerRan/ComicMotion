#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件
"""

# AWS Bedrock 配置
AWS_CONFIG = {
    'region_name': 'us-west-2',  # 根据你的AWS区域修改
    'model_id': 'us.anthropic.claude-3-haiku-20240307-v1:0'
}

# 图片处理配置
IMAGE_CONFIG = {
    'max_size': 1568,  # Claude 3.5 Sonnet支持的最大图片尺寸
    'quality': 85,     # JPEG压缩质量
    'format': 'JPEG'   # 输出格式
}

# 分析配置
ANALYSIS_CONFIG = {
    'temperature': 0.3,    # 模型温度参数
    'max_tokens': 2000,    # 最大输出token数
    'batch_size': 1        # 批处理大小（目前为1）
}