import { useEffect, useState } from "react";
import { listVideos, evaluateVideo, listEvaluations } from "@/api/endpoints";
import { Card } from "@/components/Card";
import type { Evaluation, Video } from "@/types";

interface VideoWithEval extends Video {
  latestEval?: Evaluation;
}

export function Evaluation() {
  const [videos, setVideos] = useState<VideoWithEval[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState<number | null>(null);

  const load = async () => {
    try {
      const data = await listVideos({ page: 1, page_size: 30 });
      const withEval = await Promise.all(
        data.items.map(async (v) => {
          try {
            const evals = await listEvaluations(v.id);
            return { ...v, latestEval: evals[0] };
          } catch {
            return v;
          }
        })
      );
      setVideos(withEval);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleEvaluate = async (videoId: number) => {
    setRunning(videoId);
    try {
      await evaluateVideo(videoId);
      await load();
    } finally {
      setRunning(null);
    }
  };

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>质量评测</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>
        对生成视频执行规则化质量评测：结构完整性、运动合理性、提示词契合、分辨率与时长保真
      </p>

      <Card>
        {loading ? (
          <p className="text-secondary">加载中...</p>
        ) : videos.length === 0 ? (
          <p className="text-secondary">暂无视频可评测</p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13.5 }}>
              <thead>
                <tr style={{ borderBottom: "2px solid #e5e8ef", textAlign: "left" }}>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>视频</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>引擎</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>综合评分</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>结论</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>评测时间</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>操作</th>
                </tr>
              </thead>
              <tbody>
                {videos.map((v) => (
                  <tr key={v.id} style={{ borderBottom: "1px solid #f1f3f7" }}>
                    <td style={{ padding: "10px 12px", maxWidth: 280, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {v.title}
                    </td>
                    <td style={{ padding: "10px 12px" }}>{v.engine}</td>
                    <td style={{ padding: "10px 12px" }}>
                      {v.latestEval?.overall_score != null ? (
                        <span style={{ fontWeight: 600, fontSize: 15 }}>
                          {(v.latestEval.overall_score * 100).toFixed(0)}%
                        </span>
                      ) : (
                        <span className="text-muted">未评测</span>
                      )}
                    </td>
                    <td style={{ padding: "10px 12px" }}>
                      {v.latestEval?.passed == null ? (
                        <span className="text-muted">—</span>
                      ) : v.latestEval.passed ? (
                        <span style={{ color: "#16a34a", fontWeight: 600 }}>✅ 通过</span>
                      ) : (
                        <span style={{ color: "#dc2626", fontWeight: 600 }}>❌ 未通过</span>
                      )}
                    </td>
                    <td style={{ padding: "10px 12px", fontSize: 12, color: "#6b7280" }}>
                      {v.latestEval ? new Date(v.latestEval.created_at).toLocaleString() : "—"}
                    </td>
                    <td style={{ padding: "10px 12px" }}>
                      <button
                        onClick={() => handleEvaluate(v.id)}
                        disabled={running === v.id}
                        style={{
                          background: "#fff",
                          border: "1px solid #e60012",
                          color: "#e60012",
                          padding: "4px 12px",
                          borderRadius: 6,
                          fontSize: 12.5,
                        }}
                      >
                        {running === v.id ? "评测中..." : "运行评测"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
