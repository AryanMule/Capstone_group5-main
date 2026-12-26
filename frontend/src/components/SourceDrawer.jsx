import React, { useEffect, useState } from "react";
import { X } from "lucide-react";
import { fetchSourceRows } from "../api.js";

export default function SourceDrawer({ number, edition, team, asOf, onClose }) {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!number) return;
    setLoading(true);
    fetchSourceRows(number.id, edition, team, asOf)
      .then((res) => setRows(res.rows || []))
      .catch(() => setRows([]))
      .finally(() => setLoading(false));
  }, [number, edition, team, asOf]);

  useEffect(() => {
    const onKey = (e) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  if (!number) return null;
  const s = number.source || {};
  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <div className="drawer-panel" onClick={(e) => e.stopPropagation()} role="dialog" aria-label="Source details">
        <div className="drawer-header">
          <h3 style={{ margin: 0, fontFamily: "var(--font-serif)", color: "var(--navy)" }}>{number.label}</h3>
          <button type="button" className="info-btn" onClick={onClose} aria-label="Close source drawer">
            <X size={20} />
          </button>
        </div>
        <div style={{ fontSize: "0.875rem", display: "grid", gap: 6 }}>
          <div><strong>View / Table:</strong> <code>{s.view_or_table}</code></div>
          <div><strong>Calculation:</strong> {s.calculation}</div>
          <div><strong>Filters:</strong> {s.filters}</div>
          <div><strong>Latest data date:</strong> {s.latest_date || "N/A"}</div>
          <div><strong>Underlying row count:</strong> {s.row_ref_count}</div>
        </div>
        <div className="table-wrap" style={{ flex: 1 }}>
          {loading ? (
            <div style={{ padding: 16 }}>Loading source rows…</div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>source_file</th>
                  <th>source_sheet</th>
                  <th>source_row</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r, i) => (
                  <tr key={i}>
                    <td>{r.source_file}</td>
                    <td>{r.source_sheet}</td>
                    <td>{r.source_row}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
