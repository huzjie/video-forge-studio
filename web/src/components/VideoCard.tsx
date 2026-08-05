import type { Video } from "@/types";

export function VideoCard({ video }: { video: Video }) {
  const src = video.url || (video.file_path ? `/media/outputs/${video.file_path.split(/[\\/]/).pop()}` : "");
  const meta = (video.metadata ?? {}) as Record<string, unknown>;

  return (
    <div
      style={{
        background: "#fff",
        borderRadius: 12,
        border: "1px solid #e5e8ef",
        overflow: "hidden",
        transition: "box-shadow 0.2s",
      }}
    >
      <div style={{ aspectRatio: "16/9", background: "#0f1117", position: "relative" }}>
        {src ? (
          <video src={src} controls style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        ) : (
          <div
            style={{
              width: "100%",
              height: "100%",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#4b5563",
              fontSize: 12,
            }}
          >
            无视频文件（远程生成）
          </div>
        )}
        <span
          style={{
            position: "absolute",
            top: 8,
            left: 8,
            background: "rgba(0,0,0,0.7)",
            color: "#fff",
            padding: "2px 8px",
            borderRadius: 4,
            fontSize: 11,
          }}
        >
          {video.engine}
        </span>
      </div>
      <div style={{ padding: "12px 14px" }}>
        <div style={{ fontSize: 13.5, fontWeight: 600, marginBottom: 4, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
          {video.title}
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "#9ca3af" }}>
          <span>
            {video.width}×{video.height} · {video.duration_seconds ?? "-"}s
          </span>
          <span className="mono">#{video.id}</span>
        </div>
        {typeof meta.engine === "string" && (
          <div style={{ fontSize: 11, color: "#6b7280", marginTop: 4 }}>model: {video.model ?? "auto"}</div>
        )}
      </div>
    </div>
  );
}
