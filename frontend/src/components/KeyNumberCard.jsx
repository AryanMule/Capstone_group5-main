import React from "react";
import { Info } from "lucide-react";

function formatValue(num) {
  if (num.value === null || num.value === undefined) return "—";
  if (num.unit === "USD") return `$${Number(num.value).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  return Number(num.value).toLocaleString();
}

export default function KeyNumberCard({ number, onOpenSource }) {
  const scopeLabel = number.scope === "organization" ? "Organization" : number.scope === "sprint" ? "Sprint" : "Team";
  return (
    <article className="kpi-card">
      <div className="kpi-top">
        <span className="kpi-label">{number.label}</span>
        <button
          type="button"
          className="info-btn"
          aria-label={`View source for ${number.label}`}
          onClick={() => onOpenSource(number)}
        >
          <Info size={16} />
        </button>
      </div>
      <div className="kpi-value">
        {formatValue(number)}
        {number.value !== null && number.unit !== "USD" && (
          <span className="kpi-unit">{number.unit}</span>
        )}
      </div>
      <div className="kpi-meta">
        <span className={`chip scope-${number.scope}`}>{scopeLabel}</span>
        {number.state === "stale" && <span className="chip state-stale">Stale</span>}
        {number.state === "no_data" && <span className="chip state-no_data">No data</span>}
      </div>
      {number.message && <div className="kpi-message">{number.message}</div>}
    </article>
  );
}
