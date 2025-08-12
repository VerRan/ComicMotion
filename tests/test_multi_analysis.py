#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多图片分析测试脚本
演示单图片分析 vs 多图片连续分析的差异
"""

from image_analyzer import ComicImageAnalyzer
import os


def compare_analysis_methods():
    """比较单图片分析和多图片分析的效果"""
    
    # 初始化分析器
    analyzer = ComicImageAnalyzer(region_name='us-west-2')
    image_directory = "comic_pages"
    
    if not os.path.exists(image_directory):
        print("❌ 图片目录不存在，请先运行 pdf_to_images.py")
        return
    
    print("🔬 开始对比测试：单图片 vs 多图片分析")
    print("=" * 60)
    
    # 测试1: 传统单图片分析（前6张）
    print("\n📋 测试1: 传统单图片逐张分析")
    analyzer.batch_analyze_images_limited(
        image_directory, 
        "comparison_single_analysis.txt", 
        limit=6
    )
    
    # 测试2: 多图片连续分析（同样的6张，但2批次每批3张）
    print("\n🔗 测试2: 多图片连续分析")
    analyzer.batch_analyze_images_multi(
        image_directory, 
        "comparison_multi_analysis.txt", 
        batch_size=3, 
        total_limit=6
    )
    
    print("\n✅ 对比测试完成！")
    print("📄 单图片分析结果: comparison_single_analysis.txt")
    print("📄 多图片分析结果: comparison_multi_analysis.txt")
    print("\n🔍 多图片分析的优势：")
    print("• 理解故事连续性和情节发展")
    print("• 分析角色关系和情绪变化")
    print("• 提供更好的转场和动画建议")
    print("• 减少API调用次数，提高效率")


def quick_multi_test():
    """快速多图片分析测试"""
    analyzer = ComicImageAnalyzer(region_name='us-west-2')
    image_directory = "comic_pages"
    
    if not os.path.exists(image_directory):
        print("❌ 图片目录不存在，请先运行 pdf_to_images.py")
        return
    
    print("⚡ 快速多图片分析测试（前8张图片，2批次）")
    analyzer.batch_analyze_images_multi(
        image_directory, 
        "quick_multi_test.txt", 
        batch_size=4, 
        total_limit=8
    )
    print("✅ 快速测试完成！查看 quick_multi_test.txt")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "compare":
        compare_analysis_methods()
    elif len(sys.argv) > 1 and sys.argv[1] == "quick":
        quick_multi_test()
    else:
        print("使用方法:")
        print("python test_multi_analysis.py compare  # 对比单图片vs多图片分析")
        print("python test_multi_analysis.py quick    # 快速多图片测试")
        print("python test_multi_analysis.py          # 显示帮助")