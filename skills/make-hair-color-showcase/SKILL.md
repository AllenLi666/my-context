---
name: make-hair-color-showcase
description: Create a truthful vertical close-up hair-color and texture showcase from real salon footage, matching a clean in-salon reference style with centered back-of-head framing, slow hand movement, subtle color correction, gentle slow motion, and minimal editing. Use when the user wants to emphasize real hair color, shine, smoothness, strands, gradients, or a stylist combing, separating, lifting, or swaying the finished hair rather than making a full before/process/after case video.
---

# 制作发色质感展示视频

把一段真实顾客成品素材处理成简洁的竖屏近景视频，重点展示发色、光泽、顺滑度、发丝走向和发尾质感。参考风格为真实门店环境、后脑勺居中、发型师缓慢拨动或分开发丝、轻度调色、少转场。

## 执行流程

1. 检查输入视频的方向、时长、清晰度、主体位置和隐私信息，不修改原始文件。
2. 阅读 `references/style-profile.md`，判断素材是否适合这种展示风格。
3. 阅读 `references/shooting-guide.md`。如果素材不合格，先给出具体补拍方法，不得用 AI 伪造发色、发量、长度或光泽。
4. 从真实素材中寻找以下动作：分开发丝、手掌顺发、轻提发尾、左右轻摆、自然回落。
5. 默认选择一个连续、稳定、最能表现质感的 6～10 秒片段。除非用户要求，不制作改造前后对比。
6. 生成处理建议，包括选段时间、裁切位置、速度、亮度、饱和度、锐度、封面帧和短标题。
7. 如果已经安装 FFmpeg，运行：

   `python3 scripts/render_showcase.py INPUT_VIDEO OUTPUT_FOLDER`

8. 检查输出视频，确保真实发色没有被改变、发丝没有过度锐化、肤色自然、头顶和发尾没有被错误裁掉。
9. 输出一个 MP4 初稿、一条不超过 12 个汉字的标题和一条 30～60 个汉字的朋友圈文案。

## 默认成片规格

- 画面比例：9:16 竖屏。
- 分辨率：1080×1920。
- 帧率：30 fps。
- 建议时长：6～10 秒。
- 构图：后脑勺和长发位于画面中间，完整保留头顶与主要发尾。
- 节奏：单镜头优先，必要时只做一次自然切换。
- 动作：缓慢、连续，让发丝自然落下。
- 调色：只做克制的曝光、对比度、饱和度和锐度调整。
- 声音：默认输出无声初稿，音乐在剪映中人工选择并确认版权。

## 真实性红线

- 不得把普通发质生成成镜面发质。
- 不得改变发色、渐变位置、发量、长度、密度或发尾整齐程度。
- 不得使用强磨皮影响发丝边缘和真实质感。
- 不得用 AI 补出没有拍到的发尾、头顶或顾客效果。
- 不得通过过度调色掩盖颜色不均、损伤或其他真实情况。

允许轻度调整曝光、白平衡、对比度、饱和度、画面稳定和速度，但处理前后必须仍然代表同一个真实效果。

## 输出文案

标题优先描述可见事实，例如：

- 粉棕渐变质感
- 灯光下的真实发色
- 发丝顺滑度展示

朋友圈文案使用“本次颜色或设计＋可见质感＋日常注意事项”的结构。不得虚构顾客评价，不得使用“零损伤”“百分百显白”等绝对说法。

## 与通用案例 Skill 的区别

本 Skill 适合单条成品近景和发色质感展示。需要“改造前＋操作过程＋改造后＋预约文案”的完整案例时，改用 `$make-hair-salon-video`。
