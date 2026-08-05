import type { ReactNode } from "react";

interface CardProps {
  title?: string;
  children: ReactNode;
  action?: ReactNode;
  style?: React.CSSProperties;
}

export function Card({ title, children, action, style }: CardProps) {
  return (
    <div
      style={{
        background: "#fff",
        borderRadius: 12,
        border: "1px solid #e5e8ef",
        boxShadow: "0 1px 2px rgba(16,24,40,0.06)",
        padding: 20,
        ...style,
      }}
    >
      {(title || action) && (
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 16,
          }}
        >
          {title && <h3 style={{ fontSize: 15, fontWeight: 600 }}>{title}</h3>}
          {action}
        </div>
      )}
      {children}
    </div>
  );
}
