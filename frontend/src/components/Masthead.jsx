import React from "react";

export default function Masthead({ asOf, range, team }) {
  return (
    <header className="masthead">
      <h1 className="masthead-title">THE INNOVATIVE NEWSPAPER</h1>
      <hr className="double-rule" />
      <p className="masthead-subtitle">DevOps Edition</p>
      <div className="masthead-dateline">
        <span>As of <strong>{asOf || "—"}</strong></span>
        <span>Window: <strong>{range ? `${range.start} to ${range.end}` : "—"}</strong></span>
        <span>Team: <strong>{team || "—"}</strong></span>
      </div>
    </header>
  );
}
