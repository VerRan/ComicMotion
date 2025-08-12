#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片内容分析工具
使用AWS Bedrock Claude 3.5 Sonnet模型分析漫画图片内容
"""

import boto3
import json
import base64
import os
import glob
from pathlib import Path
from PIL import Image
import io


class ComicImageAnalyzer:
    def __init__(self, region_name='us-east-1'):
        """
        初始化AWS Bedrock客户端
        
        Args:
            region_name (str): AWS区域名称
        """
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region_name
        )
        # self.model_id = "us.anthropic.claude-3-5-sonnet-20240620-v1:0"
        self.model_id = "us.anthropic.claude-3-haiku-20240307-v1:0"
    
    def encode_image(self, image_path):
        """
        将图片编码为base64格式
        
        Args:
            image_path (str): 图片文件路径
            
        Returns:
            str: base64编码的图片数据
        """
        with Image.open(image_path) as img:
            # 如果图片太大，先压缩
            if img.width > 1568 or img.height > 1568:
                img.thumbnail((1568, 1568), Image.Resampling.LANCZOS)
            
            # 转换为RGB模式（如果需要）
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 保存为字节流
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            
            # 编码为base64
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    def analyze_multiple_comic_images(self, image_paths, batch_size=4):
        """
        一次性分析多张漫画图片，理解连续性和故事情节
        
        Args:
            image_paths (list): 图片文件路径列表
            batch_size (int): 每次分析的图片数量，建议2-6张
            
        Returns:
            str: 分析结果文本
        """
        try:
            # 限制批次大小
            if len(image_paths) > batch_size:
                image_paths = image_paths[:batch_size]
            
            # 构建消息内容
            content = []
            
            # 添加所有图片
            for i, image_path in enumerate(image_paths, 1):
                image_base64 = self.encode_image(image_path)
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": image_base64
                    }
                })
            
            # 添加分析提示
            page_numbers = ", ".join([f"第{i}页" for i in range(1, len(image_paths) + 1)])
            content.append({
                "type": "text",
                "text": f"""请分析这{len(image_paths)}张连续的漫画页面（{page_numbers}），输出包括 1. 帮我识别漫画中的对话信息，不用解释，直接输出结果 2. 漫画的理解不用注重细节，直接输出理解
。"""
            })
            
            messages = [{"role": "user", "content": content}]
            
            # 调用Bedrock API
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4000,  # 增加token数量以支持更详细的分析
                    "messages": messages,
                    "temperature": 0.2   # 降低温度以获得更一致的分析
                })
            )
            
            # 解析响应
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            return f"多图片分析失败: {str(e)}"

    def analyze_comic_image(self, image_path):
        """
        分析单张漫画图片
        
        Args:
            image_path (str): 图片文件路径
            
        Returns:
            str: 分析结果文本
        """
        try:
            # 编码图片
            image_base64 = self.encode_image(image_path)
            
            # 构建请求消息
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": """输出包括 1. 帮我识别这张漫画中的对话信息，不用解释，直接输出结果 2. 漫画的理解不用注重细节，直接输出理解"""
                        }
                    ]
                }
            ]
            
            # 调用Bedrock API
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 2000,
                    "messages": messages,
                    "temperature": 0.3
                })
            )
            
            # 解析响应
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            return f"分析失败: {str(e)}"
    
    def batch_analyze_images(self, image_dir, output_file="comic_analysis.txt"):
        """
        批量分析图片目录中的所有图片
        
        Args:
            image_dir (str): 图片目录路径
            output_file (str): 输出文件路径
        """
        # 获取所有图片文件
        image_extensions = ['*.png', '*.jpg', '*.jpeg']
        image_files = []
        
        for ext in image_extensions:
            image_files.extend(glob.glob(os.path.join(image_dir, ext)))
        
        # 按文件名排序
        image_files.sort()
        
        if not image_files:
            print(f"在目录 {image_dir} 中未找到图片文件")
            return
        
        print(f"找到 {len(image_files)} 张图片，开始分析...")
        
        # 创建输出文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 漫画图片内容分析报告\n\n")
            f.write(f"分析时间: {self._get_current_time()}\n")
            f.write(f"图片总数: {len(image_files)}\n")
            f.write("=" * 80 + "\n\n")
            
            for i, image_path in enumerate(image_files, 1):
                print(f"正在分析第 {i}/{len(image_files)} 张图片: {os.path.basename(image_path)}")
                
                # 分析图片
                analysis = self.analyze_comic_image(image_path)
                
                # 写入结果
                f.write(f"## 图片 {i:03d}: {os.path.basename(image_path)}\n\n")
                f.write(f"**文件路径**: {image_path}\n\n")
                f.write("**分析结果**:\n\n")
                f.write(analysis)
                f.write("\n\n" + "-" * 80 + "\n\n")
                
                # 实时保存
                f.flush()
                
                print(f"✓ 完成分析: {os.path.basename(image_path)}")
        
        print(f"\n所有图片分析完成！结果已保存到: {output_file}")
    
    def analyze_single_image_to_file(self, image_path, output_dir="analysis_results"):
        """
        分析单张图片并保存到单独的txt文件
        
        Args:
            image_path (str): 图片文件路径
            output_dir (str): 输出目录
        """
        # 创建输出目录
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # 获取图片文件名（不含扩展名）
        image_name = Path(image_path).stem
        output_file = os.path.join(output_dir, f"{image_name}_analysis.txt")
        
        print(f"正在分析图片: {os.path.basename(image_path)}")
        
        # 分析图片
        analysis = self.analyze_comic_image(image_path)
        
        # 保存结果
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# 图片分析报告\n\n")
            f.write(f"**图片文件**: {os.path.basename(image_path)}\n")
            f.write(f"**文件路径**: {image_path}\n")
            f.write(f"**分析时间**: {self._get_current_time()}\n\n")
            f.write("## 分析结果\n\n")
            f.write(analysis)
        
        print(f"✓ 分析完成，结果保存到: {output_file}")
        return output_file
    
    def batch_analyze_images_multi(self, image_dir, output_file="comic_multi_analysis.txt", batch_size=4, total_limit=None):
        """
        使用多图片输入批量分析漫画（推荐方法）
        
        Args:
            image_dir (str): 图片目录路径
            output_file (str): 输出文件路径
            batch_size (int): 每次分析的图片数量，建议2-6张
            total_limit (int): 总共分析的图片数量限制，None表示全部
        """
        # 获取所有图片文件
        image_extensions = ['*.png', '*.jpg', '*.jpeg']
        image_files = []
        
        for ext in image_extensions:
            image_files.extend(glob.glob(os.path.join(image_dir, ext)))
        
        # 按文件名排序
        image_files.sort()
        
        if not image_files:
            print(f"在目录 {image_dir} 中未找到图片文件")
            return
        
        # 应用总数限制
        if total_limit:
            image_files = image_files[:total_limit]
        
        print(f"找到 {len(image_files)} 张图片，使用多图片批量分析模式（每批{batch_size}张）...")
        
        # 创建输出文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 漫画多图片连续分析报告\n\n")
            f.write(f"分析时间: {self._get_current_time()}\n")
            f.write(f"图片总数: {len(image_files)}\n")
            f.write(f"批次大小: {batch_size}张/批\n")
            f.write(f"分析模式: 多图片连续理解\n")
            f.write("=" * 80 + "\n\n")
            
            # 按批次处理
            batch_num = 1
            for i in range(0, len(image_files), batch_size):
                batch_images = image_files[i:i + batch_size]
                
                print(f"\n正在分析第 {batch_num} 批次 ({len(batch_images)} 张图片):")
                for img in batch_images:
                    print(f"  - {os.path.basename(img)}")
                
                # 多图片分析
                analysis = self.analyze_multiple_comic_images(batch_images, batch_size)
                
                # 写入结果
                f.write(f"## 批次 {batch_num}: 第{i+1}-{min(i+batch_size, len(image_files))}页连续分析\n\n")
                f.write("**包含图片**:\n")
                for j, img_path in enumerate(batch_images, 1):
                    f.write(f"- 第{i+j}页: {os.path.basename(img_path)}\n")
                f.write("\n**连续分析结果**:\n\n")
                f.write(analysis)
                f.write("\n\n" + "=" * 80 + "\n\n")
                
                # 实时保存
                f.flush()
                
                print(f"✓ 完成第 {batch_num} 批次分析")
                batch_num += 1
        
        print(f"\n🎉 多图片批量分析完成！")
        print(f"📄 分析报告: {output_file}")
        print(f"📊 共处理 {len(image_files)} 张图片，分 {batch_num-1} 个批次")

    def batch_analyze_images_limited(self, image_dir, output_file="comic_test_analysis.txt", limit=10):
        """
        批量分析图片目录中的前N张图片（用于测试）
        
        Args:
            image_dir (str): 图片目录路径
            output_file (str): 输出文件路径
            limit (int): 限制分析的图片数量
        """
        # 获取所有图片文件
        image_extensions = ['*.png', '*.jpg', '*.jpeg']
        image_files = []
        
        for ext in image_extensions:
            image_files.extend(glob.glob(os.path.join(image_dir, ext)))
        
        # 按文件名排序
        image_files.sort()
        
        if not image_files:
            print(f"在目录 {image_dir} 中未找到图片文件")
            return
        
        # 限制图片数量
        image_files = image_files[:limit]
        
        print(f"找到 {len(glob.glob(os.path.join(image_dir, '*.png')))} 张图片，测试模式只分析前 {len(image_files)} 张...")
        
        # 创建输出文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 漫画图片内容分析报告（测试模式）\n\n")
            f.write(f"分析时间: {self._get_current_time()}\n")
            f.write(f"测试图片数: {len(image_files)}\n")
            f.write(f"总图片数: {len(glob.glob(os.path.join(image_dir, '*.png')))}\n")
            f.write("=" * 80 + "\n\n")
            
            for i, image_path in enumerate(image_files, 1):
                print(f"正在分析第 {i}/{len(image_files)} 张图片: {os.path.basename(image_path)}")
                
                # 分析图片
                analysis = self.analyze_comic_image(image_path)
                
                # 写入结果
                f.write(f"## 图片 {i:03d}: {os.path.basename(image_path)}\n\n")
                f.write(f"**文件路径**: {image_path}\n\n")
                f.write("**分析结果**:\n\n")
                f.write(analysis)
                f.write("\n\n" + "-" * 80 + "\n\n")
                
                # 实时保存
                f.flush()
                
                print(f"✓ 完成分析: {os.path.basename(image_path)}")
        
        print(f"\n测试分析完成！结果已保存到: {output_file}")
        print(f"如需分析全部图片，请使用 batch_analyze_images() 方法")

    def _get_current_time(self):
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main():
    """主函数示例"""
    # 初始化分析器
    analyzer = ComicImageAnalyzer(region_name='us-west-2')  # 根据需要修改区域
    image_directory = "comic_pages"  # 修改为你的图片目录
    
    # # 新的多图片测试模式：分析前12张图片（3批次，每批4张）
    # print("=== 多图片连续分析测试模式 ===")

    
    # if os.path.exists(image_directory):
    #     print("🚀 使用多图片批量分析，能更好理解故事连续性...")
    #     # 多图片批量分析：每批4张图片，总共分析12张
    #     analyzer.batch_analyze_images_multi(
    #         image_directory, 
    #         "comic_multi_analysis.txt", 
    #         batch_size=4, 
    #         total_limit=12
    #     )
    # else:
    #     print(f"图片目录不存在: {image_directory}")
    #     print("请先运行 pdf_to_images.py 生成图片文件")
    #     return
    
    # print("\n" + "="*60)
    # print("🎯 多图片分析测试完成！")
    # print("📄 连续分析报告: comic_multi_analysis.txt")
    # print("💡 优势：能理解故事连续性、角色发展、情节转折")
    # print("\n可选的其他分析模式：")
    # print("1. 单图片逐张分析（传统模式）")
    # print("2. 完整多图片批量分析（处理全部图片）")
    
    # 可选：传统单图片分析模式
    # print("\n=== 传统单图片分析模式对比 ===")
    # analyzer.batch_analyze_images_limited(image_directory, "comic_single_analysis.txt", limit=2)
    
    # 示例：完整多图片分析（取消注释使用）
    # analyzer.batch_analyze_images_multi(image_directory, "comic_full_analysis.txt", batch_size=4)

    analyzer.batch_analyze_images(image_directory, "analysis_results/comic_full_analysis.txt")

if __name__ == "__main__":
    main()