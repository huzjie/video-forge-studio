import { Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "@/components/Layout";
import { Dashboard } from "@/pages/Dashboard";
import { Projects } from "@/pages/Projects";
import { Studio } from "@/pages/Studio";
import { Jobs } from "@/pages/Jobs";
import { Library } from "@/pages/Library";
import { Models } from "@/pages/Models";
import { Evaluation } from "@/pages/Evaluation";
import { Settings } from "@/pages/Settings";
import { Login } from "@/pages/Login";
import { useAuthStore } from "@/store/auth";

export default function App() {
  const token = useAuthStore((s) => s.token);

  if (!token) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    );
  }

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/projects" element={<Projects />} />
        <Route path="/studio" element={<Studio />} />
        <Route path="/jobs" element={<Jobs />} />
        <Route path="/library" element={<Library />} />
        <Route path="/models" element={<Models />} />
        <Route path="/evaluation" element={<Evaluation />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="/login" element={<Navigate to="/" replace />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}
