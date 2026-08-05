# 提示词工程指南

高质量视频生成的起点是高质量的提示词。VideoForge Studio 提供三级提示词工程能力。

## 1. 提示词增强（Prompt Enhancement）

将短想法扩展为电影级提示词，支持两种模式：

- **LLM 模式**：配置 `VIDEOFORGE_LLM_API_KEY` 后，由大模型扩写（100~200 词）。
- **规则模式**（离线兜底）：内置风格词典，按风格自动附加镜头语言、光线、氛围描述。

```bash
curl -X POST http://localhost:8000/api/v1/prompts/enhance \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"prompt": "a red sports car on mountain road", "style": "cinematic"}'
```

支持风格：`cinematic / advertising / anime / documentary / fantasy / sci-fi / horror`

## 2. 剧本创作（Script Writing）

输入主题即可生成结构化剧本，每个分镜包含：
- 旁白 narration（中文）
- 画面描述 visual（中文）
- 视频生成提示词 visual_prompt（英文，供引擎直接使用）

同样支持 LLM（JSON 输出）与模板（离线）双模式。

```bash
videoforge script generate --project 1 --topic "未来城市" --genre 科技宣传 --duration 30
```

预置题材：科技宣传 / 产品广告 / 品牌故事 / 知识科普 / 城市风光 / 赛事集锦

## 3. 分镜故事板（Storyboard）

剧本 → 分镜任务序列：
- 每个分镜生成独立视频任务（保持各自 prompt）
- **黄金比例种子链**：`scene_seed = (base_seed + i * 0x9E3779B9) & 0x7FFFFFFF`
  保证相邻分镜风格连续
- 支持按剧本一键批量提交：

```bash
videoforge generate storyboard --project 1 --script 1 --engine minimax_h3
```

## 提示词最佳实践

| 要素 | 示例 |
| --- | --- |
| 主体 + 动作 | "a white fox running through snow" |
| 环境 | "in a dense pine forest at dawn" |
| 镜头 | "slow dolly-in, shallow depth of field" |
| 光线 | "volumetric golden light, soft shadows" |
| 氛围 | "serene, magical atmosphere" |
| 风格 | "cinematic, 35mm film grain" |

负向提示词（内置默认）：`low quality, blurry, distorted, watermark, text overlay, ...`
