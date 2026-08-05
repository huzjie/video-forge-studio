const STATUS_COLORS: Record<string, string> = {
  pending: "#9ca3af",
  queued: "#2563eb",
  running: "#d97706",
  succeeded: "#16a34a",
  completed: "#16a34a",
  failed: "#dc2626",
  cancelled: "#6b7280",
  active: "#16a34a",
  archived: "#9ca3af",
};

export function StatusPill({ status }: { status: string }) {
  const color = STATUS_COLORS[status] ?? "#6b7280";
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 6,
        padding: "2px 10px",
        borderRadius: 999,
        fontSize: 12,
        fontWeight: 500,
        background: `${color}1a`,
        color,
      }}
    >
      <span
        style={{
          width: 6,
          height: 6,
          borderRadius: "50%",
          background: color,
          display: "inline-block",
        }}
      />
      {status}
    </span>
  );
}
