import { useModels } from "@/hooks/useJobs";
import { Card } from "@/components/Card";
import type { ModelInfo } from "@/types";

const ENGINE_DOCS: Record<string, string> = {
  mock: "离线演示引擎，无需任何配置即可运行完整流水线",
  minimax_h3: "MiniMax H3 开源视频模型（138B，2K 分辨率），需 MINIMAX_API_KEY",
  wan: "阿里 Wan2.x 开源视频模型，需 WAN_API_KEY",
  cogvideo: "智谱 CogVideoX 开源视频模型，需 COGVIDEO_API_KEY",
  hunyuan: "腾讯混元视频模型，需 HUNYUAN_API_KEY",
  openai_compatible: "任意 OpenAI 兼容视频端点（vLLM/SGLang/网关）",
};

export function Models() {
  const { models, health, loading } = useModels();

  const healthMap = new Map(health.map((h) => [h.engine, h]));

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>模型引擎</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>
        统一编排 MiniMax H3 / Wan / CogVideoX / HunyuanVideo 等开源视频生成模型
      </p>

      {loading ? (
        <p className="text-secondary">加载中...</p>
      ) : (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(340px, 1fr))", gap: 16 }}>
          {models.map((m: ModelInfo) => {
            const h = healthMap.get(m.engine);
            const caps = m.capabilities as Record<string, unknown>;
            return (
              <Card key={m.engine}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 8 }}>
                  <div>
                    <div style={{ fontSize: 14.5, fontWeight: 600 }}>{m.name}</div>
                    <div className="mono" style={{ fontSize: 11.5, color: "#9ca3af" }}>{m.engine}</div>
                  </div>
                  <span
                    style={{
                      fontSize: 11.5,
                      padding: "3px 10px",
                      borderRadius: 999,
                      background: m.configured ? "#16a34a1a" : "#9ca3af1a",
                      color: m.configured ? "#16a34a" : "#6b7280",
                      whiteSpace: "nowrap",
                    }}
                  >
                    {m.configured ? "✅ 已配置" : "未配置"}
                  </span>
                </div>

                <p style={{ fontSize: 12.5, color: "#6b7280", marginBottom: 12 }}>
                  {ENGINE_DOCS[m.engine] ?? m.description}
                </p>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, fontSize: 12, color: "#4b5563" }}>
                  <span>最长时长: {(caps.max_duration_seconds as number) ?? "-"}s</span>
                  <span>图生视频: {caps.supports_image_input ? "支持" : "不支持"}</span>
                  <span>负向提示: {caps.supports_negative_prompt ? "支持" : "不支持"}</span>
                  <span>随机种子: {caps.supports_seed ? "支持" : "不支持"}</span>
                </div>

                {h && (
                  <div
                    style={{
                      marginTop: 12,
                      padding: "8px 12px",
                      borderRadius: 8,
                      fontSize: 12,
                      background: h.reachable === false ? "#dc26260a" : "#f8f9fb",
                      color: h.reachable === false ? "#dc2626" : "#4b5563",
                    }}
                  >
                    {h.reachable === false
                      ? `健康检查失败: ${h.error ?? "未知错误"}`
                      : h.latency_ms != null
                        ? `可达，延迟 ${h.latency_ms}ms`
                        : h.configured
                          ? "已配置（未运行健康检查）"
                          : "未配置 API Key"}
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      )}

      <div className="mt-24">
        <Card title="配置说明">
          <p className="text-secondary" style={{ fontSize: 13, lineHeight: 1.9 }}>
            在项目根目录复制 <code className="mono">.env.example</code> 为{" "}
            <code className="mono">.env</code>，填写对应引擎的 API Key 即可启用。
            <br />
            未配置任何 Key 时，平台自动使用 <b>mock 引擎</b> 离线运行完整流水线，
            便于本地开发与 CI 验证。
          </p>
        </Card>
      </div>
    </div>
  );
}
