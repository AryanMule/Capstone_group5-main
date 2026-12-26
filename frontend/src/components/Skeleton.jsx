import React from "react";

export default function Skeleton() {
  return (
    <div>
      <div className="skeleton" style={{ height: 42, width: "68%", marginBottom: 12 }} />
      <div className="kpi-grid">
        {Array.from({ length: 8 }).map((_, i) => (
          <div key={i} className="skeleton" style={{ height: 112 }} />
        ))}
      </div>
      <div className="skeleton" style={{ height: 240 }} />
    </div>
  );
}
