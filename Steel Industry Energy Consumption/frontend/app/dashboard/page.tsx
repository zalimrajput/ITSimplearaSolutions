"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";

import {
  API_BASE_URL,
  requestApi,
  type DashboardData,
} from "../../lib/api";

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    let active = true;
    requestApi<DashboardData>("/dashboard")
      .then((data) => {
        if (active) setDashboard(data);
      })
      .catch((cause: unknown) => {
        if (active) {
          setError(
            cause instanceof Error ? cause.message : "Could not load dashboard data.",
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [refresh]);

  return (
    <main className="page-content">
      <div className="page-heading">
        <div>
          <p className="eyebrow">OVERVIEW / OBSERVED DATA</p>
          <h1>Energy dashboard</h1>
          <p className="page-intro">
            Explore actual consumption patterns from the steel industry dataset.
          </p>
        </div>
        <Link className="button button-dark" href="/predict">
          Run a prediction <span aria-hidden="true">↗</span>
        </Link>
      </div>

      {loading && (
        <div className="state-card" role="status">
          <span className="loading-dot" />
          Loading dataset visualizations…
        </div>
      )}

      {error && (
        <div className="error-card" role="alert">
          <div>
            <strong>Dashboard data is unavailable</strong>
            <p>{error}</p>
          </div>
          <button
            className="button button-secondary"
            onClick={() => {
              setLoading(true);
              setError("");
              setRefresh((value) => value + 1);
            }}
            type="button"
          >
            Retry
          </button>
        </div>
      )}

      {dashboard && (
        <>
          <div className="section-heading chart-section-heading">
            <div>
              <p className="eyebrow">OBSERVED DATA</p>
              <h2>Dataset visualizations</h2>
            </div>
            <span className="chart-count">{dashboard.charts.length} visualizations</span>
          </div>

          <section aria-label="Energy visualizations" className="chart-grid">
            {dashboard.charts.map((chart, index) => (
              <article className="chart-card" key={chart.file}>
                <div className="chart-card-heading">
                  <div>
                    <span className="chart-number">0{index + 1}</span>
                    <h3>{chart.title}</h3>
                  </div>
                  <span className="chart-symbol" aria-hidden="true">
                    ↗
                  </span>
                </div>
                <p>{chart.description}</p>
                <div className="chart-image-wrap">
                  <Image
                    alt={chart.title}
                    className="chart-image"
                    height={620}
                    loading={index < 2 ? "eager" : "lazy"}
                    src={`${API_BASE_URL}${chart.image_url}`}
                    unoptimized
                    width={1100}
                  />
                </div>
              </article>
            ))}
          </section>

          <aside className="notice-card">
            <span className="notice-icon" aria-hidden="true">
              i
            </span>
            <p>{dashboard.notice}</p>
          </aside>
        </>
      )}
    </main>
  );
}
