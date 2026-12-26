import React from "react";

export default function SectionCard({ title, chip, chipClass = "", children }) {
  return (
    <section className="section-card">
      <div className="section-header">
        <h2 className="section-title">{title}</h2>
        {chip && <span className={`chip ${chipClass}`}>{chip}</span>}
      </div>
      {children}
    </section>
  );
}
