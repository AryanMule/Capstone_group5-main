import React from "react";
import EmptyState from "./EmptyState.jsx";

export default function AttentionList({ items = [] }) {
  if (!items.length) {
    return <EmptyState message="No items flagged for attention in this edition." />;
  }
  return (
    <div>
      {items.map((a, idx) => (
        <div key={`${a.rule_id}-${a.item.ref}-${idx}`} className={`attention-card rule-${a.rule_id}`}>
          <span className={`chip ${a.rule_id === "R1" ? "badge-warning" : "badge-danger"}`}>
            {a.rule_id}
          </span>
          <div className="attention-title">
            {a.item.ref} — {a.item.title}
          </div>
          <div className="attention-reason">{a.rule_text}</div>
        </div>
      ))}
    </div>
  );
}
