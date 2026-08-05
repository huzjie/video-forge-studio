import { useEffect, useState } from "react";
import { listJobs, cancelJob } from "@/api/endpoints";
import { Card } from "@/components/Card";
import { StatusPill } from "@/components/StatusPill";
import type { Job } from "@/types";

export function Jobs() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const data = await listJobs({ page: 1, page_size: 30 });
      setJobs(data.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, []);

  const handleCancel = async (id: string) => {
    await cancelJob(id);
    load();
  };

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>任务队列</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>所有视频生成任务的实时状态（每 5 秒自动刷新）</p>

      <Card>
        {loading ? (
          <p className="text-secondary">加载中...</p>
        ) : jobs.length === 0 ? (
          <p className="text-secondary">暂无任务</p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13.5 }}>
              <thead>
                <tr style={{ borderBottom: "2px solid #e5e8ef", textAlign: "left" }}>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>任务 ID</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>引擎</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>状态</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>进度</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>提示词</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>创建时间</th>
                  <th style={{ padding: "10px 12px", color: "#6b7280", fontWeight: 500 }}>操作</th>
                </tr>
              </thead>
              <tbody>
                {jobs.map((job) => (
                  <tr key={job.id} style={{ borderBottom: "1px solid #f1f3f7" }}>
                    <td style={{ padding: "10px 12px" }} className="mono">{job.id.slice(0, 8)}</td>
                    <td style={{ padding: "10px 12px" }}>{job.engine}</td>
                    <td style={{ padding: "10px 12px" }}>
                      <StatusPill status={job.status} />
                    </td>
                    <td style={{ padding: "10px 12px" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <div style={{ width: 80, height: 6, background: "#f1f3f7", borderRadius: 3 }}>
                          <div
                            style={{
                              width: `${Math.round(job.progress * 100)}%`,
                              height: "100%",
                              background: "#e60012",
                              borderRadius: 3,
                            }}
                          />
                        </div>
                        <span style={{ fontSize: 12, color: "#6b7280" }}>{Math.round(job.progress * 100)}%</span>
                      </div>
                    </td>
                    <td style={{ padding: "10px 12px", maxWidth: 320, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {job.prompt}
                    </td>
                    <td style={{ padding: "10px 12px", fontSize: 12.5, color: "#6b7280" }}>
                      {new Date(job.created_at).toLocaleString()}
                    </td>
                    <td style={{ padding: "10px 12px" }}>
                      {job.status === "running" || job.status === "queued" ? (
                        <button
                          onClick={() => handleCancel(job.id)}
                          style={{ background: "none", border: "none", color: "#dc2626", fontSize: 12.5 }}
                        >
                          取消
                        </button>
                      ) : (
                        <span style={{ fontSize: 12, color: "#9ca3af" }}>—</span>
                      )}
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
