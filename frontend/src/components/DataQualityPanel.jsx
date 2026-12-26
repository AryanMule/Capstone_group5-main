import React, { useEffect, useState } from "react";
import { X } from "lucide-react";
import { fetchDataQuality } from "../api.js";

export default function DataQualityPanel({ open, onClose }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    if (!open) return;
    fetchDataQuality().then(setData).catch(() => setData(null));
  }, [open]);

  useEffect(() => {
    const onKey = (e) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  if (!open) return null;
  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <div className="drawer-panel" onClick={(e) => e.stopPropagation()} role="dialog" aria-label="Data quality panel">
        <div className="drawer-header">
          <h3 style={{ margin: 0, fontFamily: "var(--font-serif)", color: "var(--navy)" }}>
            Data Quality ({data?.total ?? "…"})
          </h3>
          <button type="button" className="info-btn" onClick={onClose} aria-label="Close data quality panel">
            <X size={20} />
          </button>
        </div>
        {data && (
          <>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {data.summary.map((s) => (
                <span key={s.rule} className={`chip ${s.severity === "warning" ? "badge-warning" : ""}`}>
                  {s.rule}: {s.count}
                </span>
              ))}
            </div>
            {Object.entries(data.by_rule).map(([rule, rows]) => (
              <details key={rule} style={{ border: "1px solid var(--border)", borderRadius: 8, padding: 8 }}>
                <summary style={{ cursor: "pointer", fontWeight: 600, fontSize: "0.875rem" }}>
                  {rule} ({rows.length})
                </summary>
                <div className="table-wrap" style={{ marginTop: 8, maxHeight: 220 }}>
                  <table>
                    <thead>
                      <tr>
                        <th>Severity</th>
                        <th>Entity</th>
                        <th>Message</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rows.map((r) => (
                        <tr key={r.id}>
                          <td>{r.severity}</td>
                          <td>{r.entity_id || "—"}</td>
                          <td>{r.message}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </details>
            ))}
          </>
        )}
      </div>
    </div>
  );
}
