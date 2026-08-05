# 模型引擎接入指南

VideoForge Studio 通过统一引擎抽象接入开源视频生成模型。

## 引擎总览

| engine_id | 模型 | 提供商 | 配置项 |
| --- | --- | --- | --- |
| mock | Mock (离线) | 内置 | 无 |
| minimax_h3 | MiniMax H3 (138B) | MiniMax | MINIMAX_API_KEY |
| wan | Wan2.2 t2v/i2v | 阿里 DashScope | WAN_API_KEY |
| cogvideo | CogVideoX Flash | 智谱 BigModel | COGVIDEO_API_KEY |
| hunyuan | HunyuanVideo | 腾讯云 | HUNYUAN_API_KEY |
| openai_compatible | 任意 OpenAI 兼容端点 | 自建 | OPENAI_COMPATIBLE_API_BASE/MODEL |

## 启用顺序

`VIDEOFORGE_ENGINES=mock,minimax_h3,wan,cogvideo,hunyuan,openai_compatible`

- 引擎在列表中出现且 API Key 已配置 → 启用
- `mock` 永远可用（`configured()` 恒为 True），作为兜底引擎

## MiniMax H3

```bash
MINIMAX_API_KEY=your_key
MINIMAX_API_BASE=https://api.minimaxi.com
MINIMAX_H3_MODEL=minimax-video-01
```

适配器实现：提交任务 → 轮询 task_id → 返回 video_url。支持负向提示词与 seed。

## Alibaba Wan

```bash
WAN_API_KEY=your_key
WAN_API_BASE=https://dashscope.aliyuncs.com
WAN_MODEL=wan2.2-t2v
```

基于 DashScope 异步任务 API（X-DashScope-Async: enable）。支持图生视频（reference_image）。

## Zhipu CogVideoX

```bash
COGVIDEO_API_KEY=your_key
COGVIDEO_API_BASE=https://open.bigmodel.cn
COGVIDEO_MODEL=cogvideox-flash
```

基于 BigModel v4 视频生成接口 + async-result 轮询。

## Tencent Hunyuan

```bash
HUNYUAN_API_KEY=your_key
HUNYUAN_API_SECRET=your_secret
HUNYUAN_API_BASE=https://api.hunyuan.cloud.tencent.com
HUNYUAN_MODEL=hunyuan-video
```

基于 TC3-HMAC-SHA256 签名（demo 实现，生产建议使用腾讯云 SDK）。

## OpenAI 兼容端点

```bash
OPENAI_COMPATIBLE_API_KEY=your_key
OPENAI_COMPATIBLE_API_BASE=https://your-vllm-endpoint.com
OPENAI_COMPATIBLE_MODEL=your-video-model
```

适配任何实现 `POST /v1/videos/generations` 的服务（vLLM/SGLang 视频后端、统一网关）。
响应遵循 OpenAI 风格：`data[0].url`。

## 编写自定义引擎

1. 新建 `src/videoforge/engines/my_engine.py`：

```python
from videoforge.engines.base import BaseEngine, EngineCapabilities, GenerationRequest, GenerationResult

class MyEngine(BaseEngine):
    engine_id = "my_engine"
    display_name = "My Engine"

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(requires_api_key=True)

    def configured(self) -> bool:
        return bool(os.getenv("MY_ENGINE_API_KEY"))

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        # ... 调用你的模型 ...
        return GenerationResult(url="https://.../video.mp4")
```

2. 在 `engines/registry.py` 导入并加入实例列表。
3. 将 `my_engine` 加入 `VIDEOFORGE_ENGINES` 即可。

## 统一请求参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| prompt | str | 正向提示词 |
| negative_prompt | str? | 负向提示词（引擎支持时） |
| width/height | int | 分辨率（自动就近校正） |
| duration_seconds | float | 时长 1~60s |
| fps | int | 帧率 8~60 |
| seed | int? | 随机种子（引擎支持时） |
| guidance_scale | float | 引导强度 0~20 |
| steps | int | 采样步数 1~100 |
| reference_image | str? | 图生视频参考图路径/URL |
