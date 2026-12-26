import React from "react";

export default function FreshnessStrip({ freshness = [], weekEnd }) {
  const relevant = freshness.filter((f) =>
    ["pull_request", "copilot_model_day", "copilot_cost", "commits (merged PR activity)"].includes(f.dataset)
  );
  return (
    <div className="freshness-strip" aria-label="Data freshness">
      {relevant.map((f) => {
        const partial = weekEnd && f.latest_date && f.latest_date < weekEnd;
        return (
          <span
            key={f.dataset}
            className={`freshness-pill ${partial ? "warn" : "ok"}`}
            title={`Source: ${f.source_file || f.dataset} (${f.earliest_date} to ${f.latest_date})`}
          >
            {f.dataset}: Through {f.latest_date || "N/A"}
          </span>
        );
      })}
    </div>
  );
}
