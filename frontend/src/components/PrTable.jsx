import React from "react";
import EmptyState from "./EmptyState.jsx";

export default function PrTable({ prs = [], emptyMessage = "No pull requests for this period." }) {
  if (!prs.length) return <EmptyState message={emptyMessage} />;
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>PR</th>
            <th>Title</th>
            <th>Author</th>
            <th>Cycle (h)</th>
            <th>Human reviewers</th>
            <th>Flags</th>
          </tr>
        </thead>
        <tbody>
          {prs.map((p) => (
            <tr key={p.id}>
              <td>{p.repo}#{p.pr_number}</td>
              <td>{p.title}</td>
              <td>{p.author || "—"}</td>
              <td>{p.cycle_time_hrs !== null && p.cycle_time_hrs !== undefined ? p.cycle_time_hrs : "—"}</td>
              <td>{(p.human_reviewers || []).join(", ") || "—"}</td>
              <td>
                <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                  {p.flag_large_pr === 1 && <span className="chip badge-warning">Large</span>}
                  {p.flag_self_merged === 1 && <span className="chip badge-danger">Self-merged</span>}
                  {p.flag_merged_no_approval === 1 && <span className="chip badge-danger">No approval</span>}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
