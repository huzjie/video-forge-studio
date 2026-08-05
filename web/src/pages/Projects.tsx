import { useEffect, useState } from "react";
import { createProject, listProjects, generateScript, listProjectScripts } from "@/api/endpoints";
import { Card } from "@/components/Card";
import type { Project, Script } from "@/types";

export function Projects() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [desc, setDesc] = useState("");
  const [selected, setSelected] = useState<Project | null>(null);
  const [scripts, setScripts] = useState<Script[]>([]);
  const [topic, setTopic] = useState("");
  const [genre, setGenre] = useState("科技宣传");

  const load = async () => {
    const data = await listProjects(1, 50);
    setProjects(data.items);
  };

  useEffect(() => {
    load();
  }, []);

  useEffect(() => {
    if (selected) {
      listProjectScripts(selected.id).then(setScripts);
    }
  }, [selected]);

  const handleCreate = async () => {
    if (!name.trim()) return;
    await createProject({ name, description: desc || undefined });
    setName("");
    setDesc("");
    load();
  };

  const handleGenerateScript = async () => {
    if (!selected || !topic.trim()) return;
    const result = await generateScript({
      project_id: selected.id,
      topic,
      genre,
      duration_seconds: 30,
    });
    alert(`脚本已生成：#${result.id} ${result.title}（${result.scenes.length} 个分镜）`);
    setTopic("");
    listProjectScripts(selected.id).then(setScripts);
  };

  return (
    <div>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>项目管理</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>管理创作项目，为每个项目生成剧本与分镜脚本</p>

      <div style={{ display: "grid", gridTemplateColumns: "320px 1fr", gap: 20, alignItems: "start" }}>
        <div style={{ display: "grid", gap: 20 }}>
          <Card title="新建项目">
            <div style={{ display: "grid", gap: 10 }}>
              <input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="项目名称"
                style={{ padding: "9px 12px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13.5 }}
              />
              <input
                value={desc}
                onChange={(e) => setDesc(e.target.value)}
                placeholder="项目描述（可选）"
                style={{ padding: "9px 12px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13.5 }}
              />
              <button
                onClick={handleCreate}
                style={{
                  background: "#e60012",
                  color: "#fff",
                  border: "none",
                  padding: "9px 0",
                  borderRadius: 8,
                  fontSize: 13.5,
                  fontWeight: 600,
                }}
              >
                创建项目
              </button>
            </div>
          </Card>

          <Card title="项目列表">
            {projects.length === 0 ? (
              <p className="text-secondary">暂无项目</p>
            ) : (
              <div style={{ display: "grid", gap: 6 }}>
                {projects.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => setSelected(p)}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      padding: "10px 12px",
                      borderRadius: 8,
                      border: `1px solid ${selected?.id === p.id ? "#e60012" : "#e5e8ef"}`,
                      background: selected?.id === p.id ? "#e6001208" : "#fff",
                      fontSize: 13.5,
                      textAlign: "left",
                    }}
                  >
                    <span style={{ fontWeight: 500 }}>{p.name}</span>
                    <span style={{ fontSize: 11.5, color: "#9ca3af" }}>
                      {p.video_count ?? 0} 视频
                    </span>
                  </button>
                ))}
              </div>
            )}
          </Card>
        </div>

        <Card title={selected ? `剧本生成 · ${selected.name}` : "剧本工作台"}>
          {!selected ? (
            <p className="text-secondary">从左侧选择一个项目开始创作剧本</p>
          ) : (
            <div style={{ display: "grid", gap: 16 }}>
              <div style={{ display: "flex", gap: 10 }}>
                <input
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="输入剧本主题，如：未来城市、产品发布会、城市风光"
                  style={{ flex: 1, padding: "9px 12px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13.5 }}
                />
                <select
                  value={genre}
                  onChange={(e) => setGenre(e.target.value)}
                  style={{ padding: "8px 10px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13 }}
                >
                  {["科技宣传", "产品广告", "品牌故事", "知识科普", "城市风光", "赛事集锦"].map((g) => (
                    <option key={g} value={g}>{g}</option>
                  ))}
                </select>
                <button
                  onClick={handleGenerateScript}
                  disabled={!topic.trim()}
                  style={{
                    background: "#e60012",
                    color: "#fff",
                    border: "none",
                    padding: "9px 18px",
                    borderRadius: 8,
                    fontSize: 13.5,
                    fontWeight: 600,
                    opacity: topic.trim() ? 1 : 0.6,
                  }}
                >
                  生成剧本
                </button>
              </div>

              <div style={{ display: "grid", gap: 10 }}>
                <h4 style={{ fontSize: 13.5, color: "#6b7280" }}>已有剧本（{scripts.length}）</h4>
                {scripts.length === 0 ? (
                  <p className="text-secondary">还没有剧本</p>
                ) : (
                  scripts.map((s) => (
                    <div
                      key={s.id}
                      style={{
                        border: "1px solid #e5e8ef",
                        borderRadius: 8,
                        padding: "12px 14px",
                        background: "#fafbfc",
                      }}
                    >
                      <div style={{ fontWeight: 600, fontSize: 13.5, marginBottom: 6 }}>
                        {s.title} <span style={{ color: "#9ca3af", fontWeight: 400 }}>· {s.genre}</span>
                      </div>
                      <pre style={{ fontSize: 12, color: "#4b5563", whiteSpace: "pre-wrap", fontFamily: "inherit", lineHeight: 1.7 }}>
                        {s.content}
                      </pre>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
