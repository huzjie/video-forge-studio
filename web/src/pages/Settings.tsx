import { useState } from "react";
import { Card } from "@/components/Card";
import { useAuthStore } from "@/store/auth";

export function Settings() {
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);

  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  const handleChangePassword = async () => {
    try {
      const api = (await import("@/api/client")).default;
      await api.post("/auth/change-password", {
        old_password: oldPassword,
        new_password: newPassword,
      });
      setMessage("✅ 密码修改成功");
      setOldPassword("");
      setNewPassword("");
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } };
      setMessage(`❌ ${err.response?.data?.detail ?? "修改失败"}`);
    }
  };

  return (
    <div style={{ maxWidth: 640 }}>
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>设置</h2>
      <p style={{ color: "#6b7280", marginBottom: 24 }}>账号信息与安全设置</p>

      <div style={{ display: "grid", gap: 20 }}>
        <Card title="账号信息">
          <div style={{ display: "grid", gap: 8, fontSize: 13.5 }}>
            <div>
              <span style={{ color: "#6b7280", width: 80, display: "inline-block" }}>用户名</span>
              <span className="mono">{user?.username ?? "-"}</span>
            </div>
            <div>
              <span style={{ color: "#6b7280", width: 80, display: "inline-block" }}>邮箱</span>
              <span>{user?.email ?? "-"}</span>
            </div>
            <div>
              <span style={{ color: "#6b7280", width: 80, display: "inline-block" }}>角色</span>
              <span>{user?.is_admin ? "管理员" : "普通用户"}</span>
            </div>
          </div>
        </Card>

        <Card title="修改密码">
          <div style={{ display: "grid", gap: 10 }}>
            <input
              type="password"
              value={oldPassword}
              onChange={(e) => setOldPassword(e.target.value)}
              placeholder="旧密码"
              style={{ padding: "9px 12px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13.5 }}
            />
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="新密码（至少 8 位）"
              style={{ padding: "9px 12px", borderRadius: 8, border: "1px solid #e5e8ef", fontSize: 13.5 }}
            />
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <button
                onClick={handleChangePassword}
                style={{
                  background: "#e60012",
                  color: "#fff",
                  border: "none",
                  padding: "9px 20px",
                  borderRadius: 8,
                  fontSize: 13.5,
                  fontWeight: 600,
                }}
              >
                更新密码
              </button>
              {message && <span style={{ fontSize: 13 }}>{message}</span>}
            </div>
          </div>
        </Card>

        <Card title="会话">
          <button
            onClick={logout}
            style={{
              background: "#fff",
              border: "1px solid #dc2626",
              color: "#dc2626",
              padding: "8px 20px",
              borderRadius: 8,
              fontSize: 13.5,
            }}
          >
            退出登录
          </button>
        </Card>
      </div>
    </div>
  );
}
