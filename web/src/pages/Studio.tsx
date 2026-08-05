import { useState } from "react";
import { createJob, evaluateVideo, listVideos } from "@/api/endpoints";
import { Card } from "@/components/Card";
import { VideoCard } from "@/components/VideoCard";
import { useVideos } from "@/hooks/useJobs";
import type { Job } from "@/types";

const ENGINES = ["mock", "minimax_h3", "wan", "cogvideo", "hunyuan", "openai_compatible"];

export function Studio() {
  const [prompt, setPrompt] = useState("");
  const [engine, setEngine] = useState("mock");
  const [duration, setDuration] = useState(5);
  const [submitting, setSubmitting] = useState(false);
  const [lastJob, setLastJob] = useState<Job | null>(null);
  const { videos, loading } = useVideos(6);

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    setSubmitting(true);
    try {
      const job = await createJob({
        engine,
        prompt,
        parameters: { duration_seconds: duration },
      });
      setLastJob(job);
      setPrompt("");
      setTimeout(() => {
        window.location.reload();
      }, 4000);
    } finally {
      setSubmitting(false);
    }
  };

  const handleEvaluate = async (videoId: number) => {
    await evaluateVideo(videoId);
    alert(`视频 #${videoId} 评测完成`);
  };

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>AI 创作台</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>
        输入想法 → 提示词增强 → 多引擎生成 → 质量评测，一站式视频创作流水线
      </p>

      <Card title="生成新视频">
        <div style={{ display: "grid", gap: 14 }}>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="描述你想生成的视频内容，例如：未来城市夜景，霓虹灯光下飞行的悬浮汽车掠过摩天大楼，电影级镜头语言..."
            rows={4}
            style={{
              width: "100%",
              padding: 12,
              borderRadius: 8,
              border: "1px solid #e5e8ef",
              fontSize: 14,
              resize: "vertical",
              fontFamily: "inherit",
            }}
          />
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
            <label style={{ fontSize: 13, color: "#6b7280" }}>
              引擎
              <select
                value={engine}
                onChange={(e) => setEngine(e.target.value)}
                style={{
                  marginLeft: 8,
                  padding: "8px 10px",
                  borderRadius: 8,
                  border: "1px solid #e5e8ef",
                  fontSize: 13,
                }}
              >
                {ENGINES.map((e) => (
                  <option key={e} value={e}>
                    {e}
                  </option>
                ))}
              </select>
            </label>
            <label style={{ fontSize: 13, color: "#6b7280" }}>
              时长
              <input
                type="number"
                value={duration}
                min={1}
                max={60}
                onChange={(e) => setDuration(Number(e.target.value))}
                style={{
                  marginLeft: 8,
                  width: 70,
                  padding: "8px 10px",
                  borderRadius: 8,
                  border: "1px solid #e5e8ef",
                  fontSize: 13,
                }}
              />
              秒
            </label>
            <button
              onClick={handleGenerate}
              disabled={submitting || !prompt.trim()}
              style={{
                marginLeft: "auto",
                background: "#e60012",
                color: "#fff",
                border: "none",
                padding: "9px 24px",
                borderRadius: 8,
                fontSize: 14,
                fontWeight: 600,
                opacity: submitting || !prompt.trim() ? 0.6 : 1,
              }}
            >
              {submitting ? "提交中..." : "生成视频"}
            </button>
          </div>
          {lastJob && (
            <div
              style={{
                background: "#e6001210",
                border: "1px solid #e6001240",
                padding: "10px 14px",
                borderRadius: 8,
                fontSize: 13,
              }}
            >
              任务已提交：<span className="mono">{lastJob.id}</span>（{lastJob.status}）
              — 页面将自动刷新查看结果
            </div>
          )}
        </div>
      </Card>

      <div className="mt-24">
        <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 12 }}>最近生成</h3>
        {loading ? (
          <p className="text-secondary">加载中...</p>
        ) : videos.length === 0 ? (
          <p className="text-secondary">还没有生成视频，试试上面的创作台吧</p>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: 16 }}>
            {videos.map((v) => (
              <div key={v.id} style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                <VideoCard video={v} />
                <button
                  onClick={() => handleEvaluate(v.id)}
                  style={{
                    background: "#fff",
                    border: "1px solid #e5e8ef",
                    padding: "6px 12px",
                    borderRadius: 8,
                    fontSize: 12.5,
                    color: "#e60012",
                  }}
                >
                  运行质量评测
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
