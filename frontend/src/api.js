export async function fetchMeta() {
  const res = await fetch("/api/meta");
  if (!res.ok) throw new Error(`Failed to load metadata (${res.status})`);
  return res.json();
}

export async function fetchDevOpsNewspaper(team, asOf) {
  const params = new URLSearchParams();
  if (team) params.set("team", team);
  if (asOf) params.set("as_of", asOf);
  const res = await fetch(`/api/newspaper/devops?${params.toString()}`);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Failed to load newspaper (${res.status})`);
  }
  return res.json();
}

export async function fetchSourceRows(numberId, edition, team, asOf) {
  const params = new URLSearchParams({ number_id: numberId, edition, team });
  if (asOf) params.set("as_of", asOf);
  const res = await fetch(`/api/source/devops?${params.toString()}`);
  if (!res.ok) throw new Error(`Failed to load source rows (${res.status})`);
  return res.json();
}

export async function fetchDataQuality() {
  const res = await fetch("/api/data-quality");
  if (!res.ok) throw new Error(`Failed to load data quality (${res.status})`);
  return res.json();
}
