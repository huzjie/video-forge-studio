import { NavLink, Outlet } from "react-router-dom";
import {
  Clapperboard,
  LayoutDashboard,
  FolderKanban,
  Wand2,
  ListVideo,
  Film,
  Cpu,
  Gauge,
  Settings,
  LogOut,
} from "lucide-react";
import { useAuthStore } from "@/store/auth";

const navItems = [
  { to: "/", label: "总览", icon: LayoutDashboard },
  { to: "/projects", label: "项目管理", icon: FolderKanban },
  { to: "/studio", label: "创作台", icon: Wand2 },
  { to: "/jobs", label: "任务队列", icon: ListVideo },
  { to: "/library", label: "作品库", icon: Film },
  { to: "/models", label: "模型引擎", icon: Cpu },
  { to: "/evaluation", label: "质量评测", icon: Gauge },
  { to: "/settings", label: "设置", icon: Settings },
];

export function Layout({ children }: { children: React.ReactNode }) {
  const logout = useAuthStore((s) => s.logout);

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      {/* Sidebar */}
      <aside
        style={{
          width: 220,
          background: "#1a1a2e",
          color: "#fff",
          display: "flex",
          flexDirection: "column",
          position: "fixed",
          top: 0,
          bottom: 0,
          left: 0,
          zIndex: 10,
        }}
      >
        <div
          style={{
            padding: "20px 16px",
            borderBottom: "1px solid rgba(255,255,255,0.08)",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: 8,
                background: "#e60012",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Clapperboard size={20} color="#fff" />
            </div>
            <div>
              <div style={{ fontWeight: 700, fontSize: 15 }}>VideoForge</div>
              <div style={{ fontSize: 11, opacity: 0.6 }}>Studio Console</div>
            </div>
          </div>
        </div>

        <nav style={{ flex: 1, padding: "12px 8px", overflowY: "auto" }}>
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              style={({ isActive }) => ({
                display: "flex",
                alignItems: "center",
                gap: 10,
                padding: "9px 12px",
                marginBottom: 2,
                borderRadius: 8,
                color: isActive ? "#fff" : "rgba(255,255,255,0.7)",
                background: isActive ? "#e60012" : "transparent",
                fontSize: 13.5,
                textDecoration: "none",
              })}
            >
              <item.icon size={17} />
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div style={{ padding: 12, borderTop: "1px solid rgba(255,255,255,0.08)" }}>
          <button
            onClick={logout}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              width: "100%",
              padding: "9px 12px",
              borderRadius: 8,
              background: "transparent",
              border: "none",
              color: "rgba(255,255,255,0.7)",
              fontSize: 13.5,
            }}
          >
            <LogOut size={16} />
            退出登录
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main style={{ marginLeft: 220, flex: 1, background: "#f8f9fb", minHeight: "100vh" }}>
        <div style={{ padding: 24, maxWidth: 1280, margin: "0 auto" }}>{children}</div>
      </main>
    </div>
  );
}
