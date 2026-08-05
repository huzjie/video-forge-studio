import { useEffect, useState } from "react";
import { listVideos } from "@/api/endpoints";
import { Card } from "@/components/Card";
import { VideoCard } from "@/components/VideoCard";
import type { Video } from "@/types";

export function Library() {
  const [videos, setVideos] = useState<Video[]>([]);
  const [engine, setEngine] = useState<string>("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const params: Record<string, unknown> = { page: 1, page_size: 50 };
      if (engine) params.engine = engine;
      const data = await listVideos(params);
      setVideos(data.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [engine]);

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>作品库</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>所有已生成的视频作品</p>

      <div style={{ marginBottom: 16 }}>
        <select
          value={engine}
          onChange={(e) => setEngine(e.target.value)}
          style={{ padding: "8px 10px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13 }}
        >
          <option value="">全部引擎</option>
          <option value="mock">mock</option>
          <option value="minimax_h3">minimax_h3</option>
          <option value="wan">wan</option>
          <option value="cogvideo">cogvideo</option>
          <option value="hunyuan">hunyuan</option>
        </select>
      </div>

      <Card>
        {loading ? (
          <p className="text-secondary">加载中...</p>
        ) : videos.length === 0 ? (
          <p className="text-secondary">作品库为空</p>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 16 }}>
            {videos.map((v) => (
              <VideoCard key={v.id} video={v} />
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
