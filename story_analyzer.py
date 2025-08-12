#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
故事分析和视频脚本生成工具
基于图片分析结果，生成故事梗概、关键图片识别和视频脚本
"""

import boto3
import json
import os
from pathlib import Path
from datetime import datetime


class StoryAnalyzer:
    def __init__(self, region_name='us-west-2'):
        """
        初始化故事分析器
        
        Args:
            region_name (str): AWS区域名称
        """
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region_name
        )
        self.model_id = "us.anthropic.claude-3-haiku-20240307-v1:0"
    
    def analyze_full_story(self, analysis_file_path, output_dir="story_output"):
        """
        分析完整故事并生成各种输出
        
        Args:
            analysis_file_path (str): 图片分析结果文件路径
            output_dir (str): 输出目录
        """
        if not os.path.exists(analysis_file_path):
            raise FileNotFoundError(f"分析文件不存在: {analysis_file_path}")
        
        # 创建输出目录
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # 读取分析结果
        with open(analysis_file_path, 'r', encoding='utf-8') as f:
            analysis_content = f.read()
        
        print("🔍 开始分析完整故事...")
        
        # # 1. 生成故事梗概
        # print("📖 生成故事梗概...")
        # synopsis = self._generate_story_synopsis(analysis_content)
        # synopsis_file = os.path.join(output_dir, "story_synopsis.txt")
        # self._save_content(synopsis_file, "故事梗概", synopsis)
        
        # # 2. 识别关键图片
        # print("🎯 识别关键图片...")
        # key_images = self._identify_key_images(analysis_content)
        # key_images_file = os.path.join(output_dir, "key_images.txt")
        # self._save_content(key_images_file, "关键图片分析", key_images)
        
        # # 3. 生成视频脚本
        # print("🎬 生成视频脚本...")
        # video_script = self._generate_video_script(analysis_content, synopsis)
        # script_file = os.path.join(output_dir, "video_script.txt")
        # self._save_content(script_file, "视频制作脚本", video_script)
        
        # # 4. 生成角色分析
        # print("👥 生成角色分析...")
        # character_analysis = self._analyze_characters(analysis_content)
        # character_file = os.path.join(output_dir, "character_analysis.txt")
        # self._save_content(character_file, "角色分析", character_analysis)
        
        # # 5. 生成制作指南
        # print("📋 生成制作指南...")
        # production_guide = self._generate_production_guide(synopsis, key_images, video_script)
        # guide_file = os.path.join(output_dir, "production_guide.txt")
        # self._save_content(guide_file, "视频制作指南", production_guide)
        
        # 6. 生成视频制作器配置文件
        print("⚙️ 生成视频制作器配置...")
        video_config = self._generate_video_maker_config(analysis_content)
        config_file = os.path.join(output_dir, "video_maker_config.json")
        self._save_video_config(config_file, video_config)
        
        print(f"\n✅ 故事分析完成！输出目录: {output_dir}")
        # return {
        #     "synopsis_file": synopsis_file,
        #     "key_images_file": key_images_file,
        #     "script_file": script_file,
        #     "character_file": character_file,
        #     "guide_file": guide_file,
        #     "config_file": config_file
        # }
        return {
            "config_file": config_file
        }
    
    def update_video_maker(self, analysis_file_path, video_maker_file="auto_video_maker.py"):
        """
        直接更新视频制作器的场景配置
        
        Args:
            analysis_file_path (str): 图片分析结果文件路径
            video_maker_file (str): 视频制作器文件路径
        """
        print("🔄 正在更新视频制作器配置...")
        
        # 读取分析结果
        with open(analysis_file_path, 'r', encoding='utf-8') as f:
            analysis_content = f.read()
        
        # 生成新的场景配置
        new_scenes = self._generate_video_maker_config(analysis_content)
        
        # 读取当前的视频制作器文件
        if not os.path.exists(video_maker_file):
            print(f"❌ 视频制作器文件不存在: {video_maker_file}")
            return False
        
        with open(video_maker_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找并替换scenes配置
        import re
        
        # 匹配self.scenes = [...]的模式
        pattern = r'(self\.scenes\s*=\s*\[)(.*?)(\s*\])'
        
        def format_scene(scene):
            return f'''            {{
                "image": "{scene['image']}",
                "duration": {scene['duration']},
                "narration": "{scene['narration']}",
                "effect": "{scene['effect']}"
            }}'''
        
        # 生成新的场景配置字符串
        new_scenes_str = ',\n'.join([format_scene(scene) for scene in new_scenes])
        new_scenes_block = f"[\n{new_scenes_str}\n        ]"
        
        # 替换配置
        if re.search(pattern, content, re.DOTALL):
            new_content = re.sub(pattern, f'\\1\n{new_scenes_str}\n        \\3', content, flags=re.DOTALL)
            
            # 备份原文件
            backup_file = f"{video_maker_file}.backup"
            with open(backup_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ 已备份原文件: {backup_file}")
            
            # 写入新配置
            with open(video_maker_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"✅ 已更新视频制作器配置!")
            print(f"📝 新场景配置:")
            for i, scene in enumerate(new_scenes, 1):
                print(f"  {i}. {scene['image']} - {scene['narration']} ({scene['duration']}s, {scene['effect']})")
            
            return True
        else:
            print("❌ 未找到scenes配置块，请手动更新")
            return False
    
    def _generate_story_synopsis(self, analysis_content):
        """生成故事梗概"""
        prompt = f"""基于以下漫画图片分析结果，请生成一个完整的故事梗概：

{analysis_content}

请按以下结构输出：

## 故事梗概

### 基本信息
- 故事类型：（如：冒险、爱情、悬疑等）
- 主要主题：
- 目标受众：

### 故事大纲
1. **开端**：故事如何开始，主要角色登场
2. **发展**：主要冲突和情节发展
3. **高潮**：故事的转折点和最紧张的部分
4. **结局**：故事如何结束，问题如何解决

### 核心要素
- **主要角色**：列出主要角色及其特点
- **故事背景**：时间、地点、世界观设定
- **核心冲突**：推动故事发展的主要矛盾
- **情感主线**：故事想要传达的情感和价值观

### 故事亮点
- 最吸引人的情节点
- 独特的创意元素
- 值得重点展现的场景

请用中文回答，内容要完整且有条理。"""

        return self._call_claude(prompt)
    
    def _identify_key_images(self, analysis_content):
        """识别关键图片"""
        prompt = f"""基于以下漫画分析结果，请识别出最关键的图片页面：

{analysis_content}

请按以下标准识别关键图片：

## 关键图片识别

### A级关键图片（必须包含）
选择5-8张最重要的图片，包括：
- 故事开端的关键场景
- 主要角色首次登场
- 重要情节转折点
- 高潮场景
- 结局关键画面

对每张A级关键图片，请提供：
- **图片编号**：（如：第3页、第15页等）
- **重要性说明**：为什么这张图片关键
- **故事作用**：在整个故事中的作用
- **视觉特点**：这张图片的视觉亮点
- **动画建议**：如何在视频中突出表现

### B级重要图片（建议包含）
选择8-12张重要的补充图片：
- 角色情感变化的关键时刻
- 重要对话场景
- 精彩的动作场面
- 环境氛围营造的优秀画面

对每张B级图片简要说明其价值。

### 图片使用优先级
1. **开场必用**：吸引观众的开头图片
2. **高潮必用**：故事最精彩的部分
3. **情感必用**：最能打动人心的画面
4. **结尾必用**：给观众留下深刻印象的结尾

请用中文详细分析，便于视频制作时参考。"""

        return self._call_claude(prompt)
    
    def _generate_video_script(self, analysis_content, synopsis):
        """生成视频脚本"""
        prompt = f"""基于漫画分析结果和故事梗概，生成详细的视频制作脚本：

## 漫画分析结果：
{analysis_content}

## 故事梗概：
{synopsis}

请生成一个完整的视频脚本，包括：

# 视频制作脚本

## 视频基本信息
- **建议时长**：X-X分钟
- **视频风格**：（如：动态漫画、MV风格、纪录片风格等）
- **目标平台**：（如：B站、抖音、YouTube等）

## 分镜脚本

### 开场部分（0-30秒）
- **画面**：使用哪些图片，如何展示
- **动效**：镜头运动、转场效果
- **音效**：背景音乐风格、音效需求
- **文字**：标题、字幕内容
- **节奏**：画面切换的节奏感

### 主体部分（按故事发展分段）
对每个重要情节段落：
- **时间轴**：XX秒-XX秒
- **故事内容**：这一段讲述什么
- **关键图片**：使用哪些图片（按顺序）
- **动画效果**：
  - 镜头运动（推拉摇移、缩放等）
  - 图片动效（淡入淡出、滑动、旋转等）
  - 特效处理（光效、粒子、模糊等）
- **音频设计**：
  - 背景音乐情绪
  - 音效需求
  - 是否需要配音/旁白
- **文字元素**：字幕、标注、对话框

### 结尾部分（最后30秒）
- **总结画面**：如何收尾
- **情感升华**：如何打动观众
- **行动召唤**：引导观众互动

## 技术要求
- **分辨率**：建议的视频分辨率
- **帧率**：建议的帧率设置
- **色彩处理**：色调统一建议
- **音频规格**：音频质量要求

## 制作注意事项
- 版权相关注意事项
- 平台适配建议
- 观众体验优化建议

请详细具体，便于视频制作团队执行。"""

        return self._call_claude(prompt)
    
    def _analyze_characters(self, analysis_content):
        """分析角色"""
        prompt = f"""基于漫画分析结果，请详细分析故事中的角色：

{analysis_content}

请按以下结构分析角色：

# 角色分析报告

## 主要角色

对每个主要角色，请提供：

### 角色A：[角色名称]
- **基本信息**：
  - 性别、年龄（推测）
  - 身份/职业
  - 性格特点
- **外观特征**：
  - 发型、服装风格
  - 标志性特征
  - 表情特点
- **角色弧光**：
  - 在故事中的变化和成长
  - 关键转折点
  - 最终状态
- **重要场景**：
  - 首次登场（第X页）
  - 关键表现场景
  - 情感高潮场景
- **配音建议**：
  - 声音类型建议
  - 语调特点
  - 情感表达要求

## 次要角色
简要分析重要的配角

## 角色关系图
- 主要角色之间的关系
- 关系发展变化
- 冲突与和解

## 角色塑造亮点
- 最成功的角色塑造
- 最有趣的角色互动
- 最感人的角色时刻

## 视频化建议
- 如何在视频中突出角色特点
- 角色情感表达的重点
- 角色发展的视觉呈现建议

请用中文详细分析。"""

        return self._call_claude(prompt)
    
    def _generate_production_guide(self, synopsis, key_images, video_script):
        """生成制作指南"""
        guide_content = f"""# 视频制作完整指南

## 项目概述
基于漫画内容制作的动态视频，通过AI分析生成完整制作方案。

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 制作流程

### 第一阶段：前期准备
1. **素材整理**
   - 确认所有关键图片素材
   - 检查图片质量和分辨率
   - 准备备用图片素材

2. **脚本确认**
   - 审核视频脚本
   - 确定最终时长
   - 调整分镜安排

3. **技术准备**
   - 选择制作软件（推荐：After Effects、Premiere Pro）
   - 准备音频素材
   - 设置项目参数

### 第二阶段：制作执行
1. **图片处理**
   - 统一图片尺寸和色调
   - 去除不必要的文字或水印
   - 准备动画用的分层素材

2. **动画制作**
   - 按脚本制作分镜动画
   - 添加镜头运动效果
   - 制作转场动画

3. **音频制作**
   - 选择或制作背景音乐
   - 添加音效
   - 录制配音（如需要）

### 第三阶段：后期完善
1. **整体调色**
2. **音画同步**
3. **字幕添加**
4. **最终渲染**

## 质量检查清单
- [ ] 画面流畅度
- [ ] 音画同步
- [ ] 色彩一致性
- [ ] 字幕准确性
- [ ] 整体节奏感
- [ ] 情感表达效果

## 发布建议
- **平台适配**：根据不同平台调整比例和时长
- **标题优化**：吸引人的标题和封面
- **标签设置**：相关标签提高曝光
- **互动引导**：鼓励观众点赞评论

## 注意事项
- 确保所有素材的使用权限
- 保持原作风格和精神
- 注意平台的内容规范
- 预留修改和优化时间

---
*本指南基于AI分析生成，请根据实际情况调整*"""

        return guide_content
    
    def _call_claude(self, prompt):
        """调用Claude模型"""
        try:
            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4000,
                    "messages": messages,
                    "temperature": 0.3
                })
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            return f"分析失败: {str(e)}"
    
    def _generate_video_maker_config(self, analysis_content):
        """Generate video maker configuration"""
        prompt = f"""Based on the following comic analysis results, generate a configuration file for the video maker.

{analysis_content}

Please strictly follow the JSON format below for automatic video generation:

```json
[
    {{
        "image": "comic_pages/page_XXX.png",
        "duration": X,
        "narration": "Narrative subtitle that flows with the story",
        "effect": "effect_name"
    }}
]
```

CRITICAL REQUIREMENTS for narration:
1. Create a CONTINUOUS STORY FLOW - each subtitle should connect naturally to the next
2. Use narrative storytelling language, not just scene descriptions
3. Build emotional progression throughout the sequence
4. Each subtitle should advance the story and create anticipation for what comes next
5. Maximum 45 characters per subtitle for readability
6. Use present tense and active voice for immediacy

NARRATION STYLE GUIDELINES:
- Opening: Set the mood and introduce the world ("In a world where...")
- Development: Build tension and reveal character motivations ("She discovers that...")
- Climax: Create urgency and emotional peaks ("Everything changes when...")
- Resolution: Provide closure while hinting at consequences ("Now she must...")

STORY FLOW EXAMPLES:
❌ Bad (disconnected): "Woman in forest" → "Wolves appear" → "She runs away"
✅ Good (connected): "Lost in an ancient forest..." → "...where shadows hide deadly secrets" → "...and escape seems impossible"

Technical Requirements:
1. Select 10-15 most critical image pages that tell a complete story arc
2. duration: Set 3-6 seconds based on scene importance and subtitle length
3. effect: Choose the most appropriate from the following effects:
   - "dream_fade": Dreams, memories, gentle scenes, story openings
   - "shake_zoom": Shocking, dangerous, tense scenes, action moments
   - "urgent_flash": Urgent, conflict, climax scenes, revelations
   - "transform_rotate": Transformation, awakening, change scenes, character growth
   - "climax_zoom": Final climax, decisive battle, ending scenes, resolutions

Selection criteria for story flow:
- Story opening: Establish setting and mood (1 scene)
- Rising action: Build tension and develop conflict (2-3 scenes)
- Climax: Peak emotional moment or revelation (1-2 scenes)
- Resolution: Conclusion that provides closure (1 scene)

Remember: The subtitles should read like a cohesive short story when viewed in sequence. Each line should make the viewer want to see what happens next.

Please output only the JSON array, no other explanatory text."""

        response = self._call_claude(prompt)
        
        # 提取JSON部分
        try:
            # 查找JSON代码块
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            elif "[" in response and "]" in response:
                # 直接查找JSON数组
                json_start = response.find("[")
                json_end = response.rfind("]") + 1
                json_str = response[json_start:json_end]
            else:
                raise ValueError("未找到有效的JSON格式")
            
            # 验证JSON格式
            config_data = json.loads(json_str)
            return config_data
            
        except Exception as e:
            print(f"⚠️ JSON解析失败: {e}")
            # 返回默认配置
            return [
                {
                    "image": "comic_pages/page_007.png",
                    "duration": 4,
                    "narration": "Story begins, mystery unfolds",
                    "effect": "dream_fade"
                },
                {
                    "image": "comic_pages/page_015.png", 
                    "duration": 4,
                    "narration": "Characters meet, tension rises",
                    "effect": "shake_zoom"
                },
                {
                    "image": "comic_pages/page_025.png",
                    "duration": 5, 
                    "narration": "Conflict emerges, danger appears",
                    "effect": "urgent_flash"
                },
                {
                    "image": "comic_pages/page_040.png",
                    "duration": 5,
                    "narration": "Truth revealed, transformation begins", 
                    "effect": "transform_rotate"
                },
                {
                    "image": "comic_pages/page_055.png",
                    "duration": 6,
                    "narration": "Final battle, destiny fulfilled",
                    "effect": "climax_zoom"
                }
            ]
    
    def _save_video_config(self, file_path, config_data):
        """保存视频配置到JSON文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2)
        print(f"✓ 已保存视频配置: {file_path}")
    
    def _save_content(self, file_path, title, content):
        """保存内容到文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"# {title}\n\n")
            f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(content)
        print(f"✓ 已保存: {file_path}")


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python story_analyzer.py <分析文件路径> [输出目录]")
        print("示例: python story_analyzer.py analysis_results/comic_full_analysis.txt story_output")
        return
    
    analysis_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "story_output"
    
    # 检查AWS凭证
    try:
        import boto3
        boto3.client('bedrock-runtime', region_name='us-west-2')
        print("✓ AWS凭证检查通过")
    except Exception as e:
        print(f"✗ AWS凭证配置有问题: {str(e)}")
        return
    
    # 开始分析
    analyzer = StoryAnalyzer()
    
    try:
        print(f"📚 开始分析故事文件: {analysis_file}")
        results = analyzer.analyze_full_story(analysis_file, output_dir)
        
        print(f"\n🎉 故事分析完成！")
        print(f"📁 输出目录: {output_dir}")
        print("\n📄 生成的文件：")
        for key, file_path in results.items():
            print(f"  • {os.path.basename(file_path)}")
        
        print(f"\n🎬 下一步：根据生成的脚本开始视频制作！")
        
    except Exception as e:
        print(f"\n❌ 分析失败: {str(e)}")


if __name__ == "__main__":
    main()