import React from "react";

export default function EditionTabs({ editions, activeEdition, onSelect }) {
  return (
    <nav className="edition-tabs" aria-label="Newspaper editions">
      {["Past", "Current", "Next"].map((key) => {
        const range = editions?.[key]?.range;
        return (
          <button
            key={key}
            type="button"
            className={`edition-tab ${activeEdition === key ? "active" : ""}`}
            onClick={() => onSelect(key)}
          >
            <div className="edition-tab-label">{key}</div>
            <div className="edition-tab-range">
              {range ? `${range.start} – ${range.end}` : "—"}
            </div>
          </button>
        );
      })}
    </nav>
  );
}
