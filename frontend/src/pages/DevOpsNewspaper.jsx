import React, { useCallback, useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { fetchDevOpsNewspaper, fetchMeta } from "../api.js";
import AttentionList from "../components/AttentionList.jsx";
import Controls from "../components/Controls.jsx";
import DataQualityPanel from "../components/DataQualityPanel.jsx";
import EditionTabs from "../components/EditionTabs.jsx";
import EmptyState from "../components/EmptyState.jsx";
import FreshnessStrip from "../components/FreshnessStrip.jsx";
import KeyNumberCard from "../components/KeyNumberCard.jsx";
import Masthead from "../components/Masthead.jsx";
import PrTable from "../components/PrTable.jsx";
import SectionCard from "../components/SectionCard.jsx";
import Skeleton from "../components/Skeleton.jsx";
import SourceDrawer from "../components/SourceDrawer.jsx";

export default function DevOpsNewspaper() {
  const [meta, setMeta] = useState(null);
  const [team, setTeam] = useState("QuickLedger");
  const [asOf, setAsOf] = useState("2026-12-23");
  const [edition, setEdition] = useState("Current");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [sourceNumber, setSourceNumber] = useState(null);
  const [dqOpen, setDqOpen] = useState(false);

  useEffect(() => {
    fetchMeta()
      .then((m) => {
        setMeta(m);
        if (m.default_team) setTeam(m.default_team);
        if (m.as_of_date) setAsOf(m.as_of_date);
      })
      .catch(() => {});
  }, []);

  const loadNewspaper = useCallback(() => {
    setLoading(true);
    setError(null);
    fetchDevOpsNewspaper(team, asOf)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [team, asOf]);

  useEffect(() => {
    loadNewspaper();
  }, [loadNewspaper]);

  const ed = data?.editions?.[edition];
  const teams = meta?.teams_with_prs || ["QuickLedger", "MosaicHub"];

  return (
    <div className="page">
      <Masthead asOf={data?.as_of || asOf} range={ed?.range} team={data?.team || team} />

      <Controls
        teams={teams}
        team={team}
        onTeamChange={setTeam}
        asOf={asOf}
        onAsOfChange={setAsOf}
        dqTotal={data?.data_quality_total ?? meta?.data_quality?.total ?? 0}
        onOpenDQ={() => setDqOpen(true)}
      />

      <EditionTabs editions={data?.editions} activeEdition={edition} onSelect={setEdition} />

      <FreshnessStrip freshness={data?.freshness || meta?.freshness || []} weekEnd={ed?.range?.end} />

      {loading && <Skeleton />}

      {!loading && error && (
        <div className="error-card">
          <strong>Could not load the DevOps Newspaper.</strong>
          <span>{error}</span>
          <button type="button" className="retry-btn" onClick={loadNewspaper}>Retry</button>
        </div>
      )}

      {!loading && !error && ed && (
        <>
          <div className="headline-block">
            <h2 className="headline">{ed.headline}</h2>
            <ul className="subheads">
              {ed.subheads.map((sh, i) => <li key={i}>{sh}</li>)}
            </ul>
          </div>

          <div className="kpi-grid">
            {ed.numbers.map((num) => (
              <KeyNumberCard key={num.id} number={num} onOpenSource={setSourceNumber} />
            ))}
          </div>

          <div className="layout-two">
            <div>
              <SectionCard
                title="Pull Requests"
                chip={ed.sections.prs.state === "ok" ? "Merged & Open" : ed.sections.prs.message}
                chipClass={ed.sections.prs.state === "stale" ? "state-stale" : ed.sections.prs.state === "no_data" ? "state-no_data" : "scope-team"}
              >
                {ed.sections.prs.state === "stale" ? (
                  <EmptyState message={ed.sections.prs.message} />
                ) : (
                  <>
                    {ed.sections.prs.cycle_time_chart.length > 0 ? (
                      <>
                        <div style={{ width: "100%", height: 240, marginBottom: 16 }}>
                          <ResponsiveContainer>
                            <BarChart data={ed.sections.prs.cycle_time_chart} margin={{ bottom: 20 }}>
                              <CartesianGrid strokeDasharray="3 3" stroke="#ece8df" />
                              <XAxis dataKey="short_label" interval={0} angle={-35} textAnchor="end" tick={{ fontSize: 10 }} />
                              <YAxis tick={{ fontSize: 11 }} unit=" h" />
                              <Tooltip
                                formatter={(val) => [`${val} h`, "Cycle time"]}
                                labelFormatter={(_, payload) => {
                                  const p = payload?.[0]?.payload;
                                  return p ? `${p.label} — ${p.title}` : "";
                                }}
                              />
                              <Bar dataKey="cycle_time_hrs" name="Cycle time (h)" fill="#1D5A8A" radius={[4, 4, 0, 0]} />
                            </BarChart>
                          </ResponsiveContainer>
                        </div>
                        <div className="chart-caption">Source: pull_request (merged PRs only; unmerged NULL cycle times excluded).</div>
                      </>
                    ) : (
                      <EmptyState message={ed.sections.prs.message || "No merged PR cycle times for this period."} />
                    )}

                    <h3 style={{ fontSize: "0.95rem", color: "var(--navy)", margin: "16px 0 8px" }}>
                      Merged PRs ({ed.sections.prs.merged.length})
                    </h3>
                    <PrTable prs={ed.sections.prs.merged} emptyMessage={ed.sections.prs.message || "No merged PRs in this period."} />
                  </>
                )}
              </SectionCard>

              <SectionCard title="Commits (merged PR activity)" chip="Team repos via team_repo" chipClass="scope-team">
                {ed.sections.commits.state === "ok" ? (
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Date</th>
                          <th>Repo</th>
                          <th>PR #</th>
                          <th>Author</th>
                          <th>+Additions</th>
                          <th>-Deletions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {ed.sections.commits.rows.map((r) => (
                          <tr key={r.id}>
                            <td>{r.day_date}</td>
                            <td>{r.repo}</td>
                            <td>{r.pr_number}</td>
                            <td>{r.author || "—"}</td>
                            <td>{r.additions}</td>
                            <td>{r.deletions}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <EmptyState message={ed.sections.commits.message || "No commits recorded for this team"} />
                )}
              </SectionCard>

              <SectionCard title="Delivery Flow" chip="Sprint-level, not weekly" chipClass="scope-sprint">
                {edition === "Next" ? (
                  <EmptyState message={ed.sections.flow.message || "No flow data yet."} />
                ) : (ed.sections.flow.sprints || []).length > 0 ? (
                  ed.sections.flow.sprints.map((sp) => (
                    <div key={sp.sprint_name} style={{ marginBottom: 16 }}>
                      <h3 style={{ fontSize: "0.95rem", color: "var(--navy)", margin: "8px 0" }}>
                        {sp.label} ({sp.count} rows)
                      </h3>
                      {sp.rows.length > 0 ? (
                        <div className="table-wrap">
                          <table>
                            <thead>
                              <tr>
                                <th>Item ID</th>
                                <th>Title</th>
                                <th>State</th>
                                <th>Cycle (h)</th>
                              </tr>
                            </thead>
                            <tbody>
                              {sp.rows.slice(0, 50).map((f) => (
                                <tr key={f.id}>
                                  <td>{f.work_item_id}</td>
                                  <td>{f.title}</td>
                                  <td>{f.current_state}</td>
                                  <td>{f.total_cycle_time_hrs}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      ) : (
                        <EmptyState message={`No flow rows for ${sp.sprint_name}.`} />
                      )}
                    </div>
                  ))
                ) : (
                  <EmptyState message="No sprint flow records overlap this week." />
                )}
              </SectionCard>

              <SectionCard title="Copilot Cost (Daily)" chip="Organization level, not per team" chipClass="scope-organization">
                {ed.sections.copilot.cost_state === "ok" && ed.sections.copilot.daily_cost_chart.length > 0 ? (
                  <>
                    <div style={{ width: "100%", height: 220 }}>
                      <ResponsiveContainer>
                        <LineChart data={ed.sections.copilot.daily_cost_chart}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#ece8df" />
                          <XAxis dataKey="day_date" tick={{ fontSize: 11 }} />
                          <YAxis tick={{ fontSize: 11 }} />
                          <Tooltip />
                          <Line type="monotone" dataKey="gross_usd" name="Gross USD" stroke="#0F2B46" strokeWidth={2.5} dot={{ r: 3 }} />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                    <div className="chart-caption">Source: v_cost_daily (single breakdown = 'date'; organization level).</div>
                  </>
                ) : (
                  <EmptyState message={ed.sections.copilot.cost_message || "No data for this period"} />
                )}
              </SectionCard>
            </div>

            <aside>
              <SectionCard
                title="Needs Attention"
                chip={ed.sections.prs.state === "stale" ? ed.sections.prs.message : `${ed.attention.length} flagged`}
                chipClass={ed.sections.prs.state === "stale" ? "state-stale" : ed.attention.length ? "badge-warning" : ""}
              >
                {ed.sections.prs.state === "stale" ? (
                  <EmptyState message={ed.sections.prs.message} />
                ) : (
                  <AttentionList items={ed.attention} />
                )}
              </SectionCard>
            </aside>
          </div>
        </>
      )}

      <SourceDrawer
        number={sourceNumber}
        edition={edition}
        team={team}
        asOf={asOf}
        onClose={() => setSourceNumber(null)}
      />

      <DataQualityPanel open={dqOpen} onClose={() => setDqOpen(false)} />
    </div>
  );
}
