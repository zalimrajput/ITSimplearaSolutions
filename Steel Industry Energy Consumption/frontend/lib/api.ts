export const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"
).replace(/\/$/, "");

export type DashboardData = {
  metrics: {
    label: string;
    value: string;
    detail: string;
  }[];
  charts: {
    file: string;
    title: string;
    description: string;
    image_url: string;
  }[];
  notice: string;
};

export type PredictionResult = {
  prediction: number;
  unit: string;
  model: string;
};

function getErrorMessage(payload: unknown): string {
  if (typeof payload !== "object" || payload === null || !("detail" in payload)) {
    return "The API returned an unexpected response.";
  }

  const detail = payload.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (
          typeof item === "object" &&
          item !== null &&
          "msg" in item &&
          typeof item.msg === "string"
        ) {
          return item.msg;
        }
        return "Invalid input.";
      })
      .join(" ");
  }
  return "The API returned an unexpected response.";
}

export async function requestApi<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, init);
  } catch {
    throw new Error(
      `Could not connect to the backend at ${API_BASE_URL}. Start FastAPI and try again.`,
    );
  }

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("The backend returned a response that was not valid JSON.");
  }

  if (!response.ok) {
    throw new Error(getErrorMessage(payload));
  }
  return payload as T;
}
