"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { requestApi, type PredictionResult } from "../../lib/api";

const LOAD_TYPES = ["Light_Load", "Medium_Load", "Maximum_Load"] as const;

const NUMBER_FIELDS = [
  {
    name: "Lagging_Current_Reactive.Power_kVarh",
    label: "Lagging reactive power",
    min: 0,
    step: "any",
  },
  {
    name: "Leading_Current_Reactive_Power_kVarh",
    label: "Leading reactive power",
    min: 0,
    step: "any",
  },
  {
    name: "Lagging_Current_Power_Factor",
    label: "Lagging power factor",
    min: 0,
    max: 100,
    step: "any",
  },
  {
    name: "Leading_Current_Power_Factor",
    label: "Leading power factor",
    min: 0,
    max: 100,
    step: "any",
  },
  { name: "NSM", label: "Seconds from midnight", min: 0, max: 86399, step: 1 },
] as const;

type PredictionInputValues = {
  date: string;
  "Lagging_Current_Reactive.Power_kVarh": string;
  Leading_Current_Reactive_Power_kVarh: string;
  Lagging_Current_Power_Factor: string;
  Leading_Current_Power_Factor: string;
  NSM: string;
  Load_Type: (typeof LOAD_TYPES)[number];
};

export default function PredictionPage() {
  const [values, setValues] = useState<PredictionInputValues>({
    date: "",
    "Lagging_Current_Reactive.Power_kVarh": "",
    Leading_Current_Reactive_Power_kVarh: "",
    Lagging_Current_Power_Factor: "",
    Leading_Current_Power_Factor: "",
    NSM: "",
    Load_Type: "Medium_Load",
  });
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setResult(null);

    const numericValues: Record<string, number> = {};
    for (const field of NUMBER_FIELDS) {
      const value = values[field.name];
      if (value.trim() === "") {
        setError(`Enter a value for ${field.label}.`);
        return;
      }
      const numericValue = Number(value);
      if (!Number.isFinite(numericValue)) {
        setError(`${field.label} must be a valid number.`);
        return;
      }
      numericValues[field.name] = numericValue;
    }

    setSubmitting(true);
    try {
      const prediction = await requestApi<PredictionResult>("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          date: values.date,
          ...numericValues,
          Load_Type: values.Load_Type,
        }),
      });
      setResult(prediction);
    } catch (cause: unknown) {
      setError(
        cause instanceof Error ? cause.message : "The model could not make a prediction.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  function updateValue<K extends keyof PredictionInputValues>(
    name: K,
    value: PredictionInputValues[K],
  ) {
    setValues((current) => ({ ...current, [name]: value }));
    setResult(null);
  }

  return (
    <main className="page-content">
      <div className="page-heading">
        <div>
          <p className="eyebrow">PREDICTION / BASELINE PIPELINE</p>
          <h1>Estimate energy use</h1>
          <p className="page-intro">
            Enter the original operating measurements. The API derives the
            model features automatically.
          </p>
        </div>
        <Link className="text-link" href="/dashboard">
          View dashboard <span aria-hidden="true">↗</span>
        </Link>
      </div>

      {error && (
        <div className="error-card form-error" role="alert">
          <div>
            <strong>Could not complete the request</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      <div className="prediction-layout">
        <form className="form-card" onSubmit={handleSubmit}>
          <div className="form-heading">
            <div>
              <p className="eyebrow">ORIGINAL INPUTS</p>
              <h2>Operating conditions</h2>
            </div>
            <span className="input-count">7 inputs</span>
          </div>

          <div className="feature-grid">
            <label className="field-group">
              <span className="field-label">Date and time</span>
              <span className="field-description">
                Timestamp used to derive hour, month, day, and weekend status.
              </span>
              <input
                onChange={(event) => updateValue("date", event.target.value)}
                required
                type="datetime-local"
                value={values.date}
              />
            </label>
            {NUMBER_FIELDS.map((field) => (
              <label className="field-group" key={field.name}>
                <span className="field-label">{field.label}</span>
                <input
                  max={"max" in field ? field.max : undefined}
                  min={field.min}
                  onChange={(event) =>
                    updateValue(field.name, event.target.value)
                  }
                  required
                  step={field.step}
                  type="number"
                  value={values[field.name]}
                />
              </label>
            ))}
            <label className="field-group">
              <span className="field-label">Load type</span>
              <span className="field-description">Production load category.</span>
              <select
                onChange={(event) => {
                  const loadType = LOAD_TYPES.find(
                    (option) => option === event.target.value,
                  );
                  if (loadType) updateValue("Load_Type", loadType);
                }}
                value={values.Load_Type}
              >
                {LOAD_TYPES.map((loadType) => (
                  <option key={loadType} value={loadType}>
                    {loadType.replaceAll("_", " ")}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="form-footer">
            <p>
              FastAPI engineers 11 model features before the saved pipeline
              predicts Usage_kWh.
            </p>
            <button
              className="button button-dark submit-button"
              disabled={submitting}
              type="submit"
            >
              {submitting ? "Calculating…" : "Predict energy use"}
              {!submitting && <span aria-hidden="true">↗</span>}
            </button>
          </div>
        </form>

        <aside className={`result-panel${result ? " result-panel-ready" : ""}`}>
          <div className="result-panel-top">
            <span className="result-label">PREDICTION RESULT</span>
            <span className="result-pulse" />
          </div>
          {result ? (
            <>
              <p className="result-caption">Estimated energy consumption</p>
              <strong className="result-number">
                {result.prediction.toLocaleString(undefined, {
                  maximumFractionDigits: 2,
                })}{" "}
                <span>{result.unit}</span>
              </strong>
              <div className="result-divider" />
              <p className="result-footnote">
                Calculated with {result.model} from the 7 original inputs.
              </p>
            </>
          ) : (
            <>
              <div className="result-placeholder" aria-hidden="true">
                <span>kWh</span>
                <i />
                <i />
                <i />
                <i />
                <i />
                <i />
              </div>
              <p className="result-caption">Your model estimate will appear here</p>
              <p className="result-footnote">
                Submit all 7 original inputs to run the saved pipeline.
              </p>
            </>
          )}
        </aside>
      </div>
    </main>
  );
}
