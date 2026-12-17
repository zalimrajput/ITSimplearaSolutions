import Image from "next/image";
import Link from "next/link";

import { API_BASE_URL } from "../lib/api";

export default function Home() {
  return (
    <main className="page-content home-content">
      <section className="hero-panel">
        <div className="hero-copy">
          <p className="eyebrow hero-eyebrow">
            <span className="status-dot" />
            INDUSTRIAL ENERGY / MODEL INSIGHTS
          </p>
          <h1>
            Make every
            <br />
            kilowatt <span>count.</span>
          </h1>
          <p className="hero-description">
            Explore steel production energy patterns and forecast consumption
            with a trained machine-learning pipeline.
          </p>
          <div className="hero-actions">
            <Link className="button button-lime" href="/dashboard">
              Explore dashboard <span aria-hidden="true">↗</span>
            </Link>
            <Link className="button button-outline" href="/predict">
              Make a prediction
            </Link>
          </div>
          <div className="hero-footnote">
            <span>01</span> A clearer view of energy performance
          </div>
        </div>
        <div className="hero-visual" aria-label="Energy dataset preview">
          <div className="visual-topline">
            <span>OBSERVED DATA / 2018</span>
            <span className="visual-live">
              <i /> READY
            </span>
          </div>
          <div className="visual-center">
            <span className="visual-overline">ENERGY INTELLIGENCE</span>
            <div className="visual-wordmark">
              <span>STEEL</span>
              <span>↗</span>
            </div>
            <p>Historical energy use, grouped by hour of day.</p>
          </div>
          <div className="visual-graph">
            <Image
              alt="Mean observed energy consumption by hour"
              className="hero-data-chart"
              height={620}
              loading="eager"
              src={`${API_BASE_URL}/charts/energy_by_hour.png`}
              unoptimized
              width={1100}
            />
          </div>
          <div className="visual-bottomline">
            <span>OBSERVED HOURLY PROFILE</span>
            <span>24H · kWh</span>
          </div>
          <div className="visual-orbit orbit-one" />
          <div className="visual-orbit orbit-two" />
        </div>
      </section>

    </main>
  );
}
