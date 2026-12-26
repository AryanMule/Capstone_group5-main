"""Boundary-week and performance tests for DevOps close-out."""

import time

from backend.newspaper import build_devops_newspaper


def test_boundary_weeks_and_overlap():
    for as_of in ("2026-12-16", "2026-12-23", "2026-12-30", "2027-01-05"):
        data = build_devops_newspaper(team="QuickLedger", as_of=as_of)
        for ed_name, ed in data["editions"].items():
            for num in ed["numbers"]:
                if num["state"] != "ok":
                    assert num["value"] is None, f"{as_of} {ed_name} {num['id']} should be None"

    # 2026-12-16: Past is 7-13 Dec, Current is 14-20 Dec (overlaps Sprint 23 & Sprint 24)
    d16 = build_devops_newspaper(team="QuickLedger", as_of="2026-12-16")
    assert d16["editions"]["Past"]["range"] == {"start": "2026-12-07", "end": "2026-12-13"}
    assert d16["editions"]["Current"]["range"] == {"start": "2026-12-14", "end": "2026-12-20"}
    cur_sprints = [s["sprint_name"] for s in d16["editions"]["Current"]["sections"]["flow"]["sprints"]]
    assert cur_sprints == ["Sprint 23", "Sprint 24"]

    # 2026-12-23: Past open/pending is no_data ("Not tracked historically"), Next flow mentions Sprint 25
    d23 = build_devops_newspaper(team="QuickLedger", as_of="2026-12-23")
    past_open = next(n for n in d23["editions"]["Past"]["numbers"] if n["id"] == "prs_open")
    assert past_open["state"] == "no_data"
    assert past_open["message"] == "Not tracked historically"
    assert "Sprint 25 starts 2026-12-30" in d23["editions"]["Next"]["sections"]["flow"]["message"]
    assert d23["editions"]["Next"]["sections"]["flow"]["sprints"] == []

    # 2027-01-05: Current actuals are stale
    d05 = build_devops_newspaper(team="QuickLedger", as_of="2027-01-05")
    cur_merged = next(n for n in d05["editions"]["Current"]["numbers"] if n["id"] == "prs_merged")
    assert cur_merged["state"] == "stale"
    assert cur_merged["message"].startswith("Data not updated since")


def test_performance_under_5s():
    for team in ("QuickLedger", "MosaicHub"):
        t0 = time.perf_counter()
        build_devops_newspaper(team=team, as_of="2026-12-23")
        cold = time.perf_counter() - t0
        t1 = time.perf_counter()
        build_devops_newspaper(team=team, as_of="2026-12-23")
        warm = time.perf_counter() - t1
        assert cold < 5.0, f"{team} cold took {cold:.3f}s"
        assert warm < 5.0, f"{team} warm took {warm:.3f}s"
