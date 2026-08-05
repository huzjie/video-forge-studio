import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { login, register } from "@/api/endpoints";
import { useAuthStore } from "@/store/auth";
import { Clapperboard } from "lucide-react";

export function Login() {
  const navigate = useNavigate();
  const setToken = useAuthStore((s) => s.setToken);
  const setUser = useAuthStore((s) => s.setUser);

  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setError(null);
    setLoading(true);
    try {
      if (mode === "login") {
        const data = await login(username, password);
        setToken(data.access_token);
        try {
          const api = (await import("@/api/client")).default;
          const me = await api.get("/users/me");
          setUser(me.data);
        } catch {
          /* user profile is best-effort */
        }
        navigate("/");
      } else {
        await register({ email, username, password });
        setMode("login");
        setError("注册成功，请登录");
      }
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } };
      setError(err.response?.data?.detail ?? "操作失败，请重试");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "linear-gradient(135deg, #1a1a2e 0%, #2d2d44 100%)",
      }}
    >
      <div
        style={{
          width: 380,
          background: "#fff",
          borderRadius: 16,
          padding: "36px 32px",
          boxShadow: "0 24px 64px rgba(0,0,0,0.3)",
        }}
      >
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div
            style={{
              width: 52,
              height: 52,
              borderRadius: 12,
              background: "#e60012",
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              marginBottom: 12,
            }}
          >
            <Clapperboard size={28} color="#fff" />
          </div>
          <h1 style={{ fontSize: 20, fontWeight: 700 }}>VideoForge Studio</h1>
          <p style={{ fontSize: 12.5, color: "#6b7280", marginTop: 4 }}>
            开源视频生成智能创作平台
          </p>
        </div>

        <div style={{ display: "flex", marginBottom: 20, borderBottom: "2px solid #f1f3f7" }}>
          {(["login", "register"] as const).map((m) => (
            <button
              key={m}
              onClick={() => {
                setMode(m);
                setError(null);
              }}
              style={{
                flex: 1,
                padding: "10px 0",
                background: "none",
                border: "none",
                fontSize: 14,
                fontWeight: 600,
                color: mode === m ? "#e60012" : "#9ca3af",
                borderBottom: mode === m ? "2px solid #e60012" : "2px solid transparent",
                marginBottom: -2,
              }}
            >
              {m === "login" ? "登录" : "注册"}
            </button>
          ))}
        </div>

        <div style={{ display: "grid", gap: 12 }}>
          {mode === "register" && (
            <input
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              type="email"
              placeholder="邮箱"
              style={inputStyle}
            />
          )}
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder={mode === "login" ? "用户名 / 邮箱" : "用户名（至少 3 位）"}
            style={inputStyle}
          />
          <input
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            type="password"
            placeholder="密码"
            style={inputStyle}
            onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
          />

          {error && (
            <div
              style={{
                fontSize: 12.5,
                padding: "8px 12px",
                borderRadius: 8,
                background: error.startsWith("注册成功") ? "#16a34a1a" : "#dc26260a",
                color: error.startsWith("注册成功") ? "#16a34a" : "#dc2626",
              }}
            >
              {error}
            </div>
          )}

          <button
            onClick={handleSubmit}
            disabled={loading || !username || !password}
            style={{
              background: "#e60012",
              color: "#fff",
              border: "none",
              padding: "11px 0",
              borderRadius: 8,
              fontSize: 14.5,
              fontWeight: 600,
              opacity: loading || !username || !password ? 0.6 : 1,
            }}
          >
            {loading ? "处理中..." : mode === "login" ? "登 录" : "注 册"}
          </button>
        </div>

        <p style={{ textAlign: "center", fontSize: 11.5, color: "#9ca3af", marginTop: 20 }}>
          默认管理员：admin / admin12345（请尽快修改）
        </p>
      </div>
    </div>
  );
}

const inputStyle: React.CSSProperties = {
  width: "100%",
  padding: "10px 12px",
  borderRadius: 8,
  border: "1px solid #e5e8ef",
  fontSize: 14,
  boxSizing: "border-box",
};
