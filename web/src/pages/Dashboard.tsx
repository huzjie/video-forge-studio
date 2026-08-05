import { useVideos, useJobs, useModels } from "@/hooks/useJobs";
import { Card } from "@/components/Card";
import { StatCard } from "@/components/StatCard";
import { StatusPill } from "@/components/StatusPill";

export function Dashboard() {
  const { videos } = useVideos(6);
  const { jobs } = useJobs(8, 10000);
  const { models } = useModels();

  const succeeded = jobs.filter((j) => j.status === "succeeded").length;
  const running = jobs.filter((j) => j.status === "running" || j.status === "queued").length;
  const failed = jobs.filter((j) => j.status === "failed").length;
  const configuredModels = models.filter((m) => m.configured).length;

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>总览</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>
        VideoForge Studio — 开源视频生成模型统一编排与创作平台
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 16, marginBottom: 24 }}>
        <StatCard label="视频作品" value={videos.length} sub="全部引擎产出" />
        <StatCard label="成功任务" value={succeeded} color="#16a34a" sub="已完成生成" />
        <StatCard label="进行中任务" value={running} color="#d97706" sub="排队/运行中" />
        <StatCard label="失败任务" value={failed} color="#dc2626" sub="需要关注" />
        <StatCard label="已配置引擎" value={`${configuredModels}/${models.length}`} color="#2563eb" sub="可用引擎数" />
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
        <Card title="最近任务">
          {jobs.length === 0 ? (
            <p className="text-secondary">暂无任务</p>
          ) : (
            <div style={{ display: "grid", gap: 8 }}>
              {jobs.map((j) => (
                <div
                  key={j.id}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    padding: "9px 12px",
                    border: "1px solid #f1f3f7",
                    borderRadius: 8,
                  }}
                >
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontSize: 13, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {j.prompt}
                    </div>
                    <div style={{ fontSize: 11.5, color: "#9ca3af" }} className="mono">
                      {j.id.slice(0, 8)} · {j.engine}
                    </div>
                  </div>
                  <StatusPill status={j.status} />
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card title="模型引擎">
          {models.length === 0 ? (
            <p className="text-secondary">加载中...</p>
          ) : (
            <div style={{ display: "grid", gap: 8 }}>
              {models.map((m) => (
                <div
                  key={m.engine}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    padding: "9px 12px",
                    border: "1px solid #f1f3f7",
                    borderRadius: 8,
                  }}
                >
                  <div>
                    <div style={{ fontSize: 13, fontWeight: 500 }}>{m.name}</div>
                    <div style={{ fontSize: 11.5, color: "#9ca3af" }} className="mono">
                      {m.engine}
                    </div>
                  </div>
                  <span
                    style={{
                      fontSize: 12,
                      padding: "2px 10px",
                      borderRadius: 999,
                      background: m.configured ? "#16a34a1a" : "#9ca3af1a",
                      color: m.configured ? "#16a34a" : "#6b7280",
                    }}
                  >
                    {m.configured ? "已配置" : "未配置"}
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
