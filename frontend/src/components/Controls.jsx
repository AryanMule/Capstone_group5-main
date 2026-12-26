import React from "react";
import { ShieldAlert } from "lucide-react";

export default function Controls({ teams, team, onTeamChange, asOf, onAsOfChange, dqTotal, onOpenDQ }) {
  return (
    <div className="controls-row">
      <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
        <div className="control-group">
          <label htmlFor="team-select">Team</label>
          <select id="team-select" value={team} onChange={(e) => onTeamChange(e.target.value)}>
            {teams.map((t) => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>
        <div className="control-group">
          <label htmlFor="asof-input">As-of date</label>
          <input
            id="asof-input"
            type="date"
            value={asOf}
            onChange={(e) => onAsOfChange(e.target.value)}
          />
        </div>
      </div>
      <button type="button" className="dq-btn" onClick={onOpenDQ}>
        <ShieldAlert size={16} />
        Data quality ({dqTotal})
      </button>
    </div>
  );
}
