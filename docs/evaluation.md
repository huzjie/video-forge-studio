# 质量评测指南

VideoForge Studio 内置规则化视频质量评测，无需外部模型即可运行。

## 评测维度（5 维加权）

| 指标 | 权重 | 说明 |
| --- | --- | --- |
| structure 结构完整性 | 0.35 | 容器格式合法（ftyp/moov/mdat）、文件可解析 |
| motion 运动合理性 | 0.25 | 内容体积/运动表现代理指标 |
| prompt 提示词契合 | 0.20 | 生成内容与提示词关键词重合度 |
| resolution 分辨率保真 | 0.10 | 宽高与请求一致 |
| duration 时长保真 | 0.10 | 时长在容差范围内（±10%） |

## 通过标准

- 综合评分 ≥ `VIDEOFORGE_EVAL_THRESHOLD_STRUCTURE`（默认 0.70）
- 结构完整性 ≥ 同一阈值

## 触发方式

```bash
# CLI
videoforge eval video 1

# API
curl -X POST http://localhost:8000/api/v1/evaluations/video/1 \
  -H "Authorization: Bearer $TOKEN"

# Web：作品库 → 运行质量评测
```

生成任务完成时**自动触发**评测，无需手动操作。

## 报告解读

```markdown
## 视频质量评测报告
- **综合评分**: 0.83 / 1.00
- **结构完整性**: 1.00
- **运动合理性**: 0.80
- **提示词契合**: 1.00
- **分辨率保真**: 1.00
- **时长保真**: 1.00
- **文件大小**: 1472 bytes

**结论**: ✅ 通过
```

## 评测机制说明

- **结构解析**：直接读取 MP4 容器二进制，解析 mvhd（时长）、自定义 vfrg（分辨率）box。
- **提示词契合**：检查生成内容中是否嵌入请求 prompt（mock 引擎嵌入前 64 字节）。
- **可替换性**：`QualityChecker` 接口稳定，生产可替换为 VLM 视觉评测
  （GPT-4V / Qwen-VL）获得语义级评分。

## 查询评测

```bash
# 最新评测
GET /api/v1/evaluations/video/{id}/latest

# 评测历史
GET /api/v1/evaluations/video/{id}
```
