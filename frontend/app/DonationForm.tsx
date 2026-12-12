
"use client";

import { FormEvent, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface MatchedReceiver {
  receiver_id: number;
  name: string;
  distance_km: number;
  capacity_servings: number;
  reason: string;
}

interface ReceiverResponse {
  receiver: string;
  receiver_id: number;
  response: string;
}

interface DonationResult {
  status: string;
  message: string;
  food_name: string;
  safety_status: string;
  safety_reasons: string[];
  matched_receivers: MatchedReceiver[];
  selected_receiver: string | null;
  receiver_request_status: string | null;
  receiver_responses: ReceiverResponse[];
  pickup_status: string;
  agent_response: string;
}

type ReceiverScenario =
  | "pending"
  | "first_accepts"
  | "fallback"
  | "all_decline";

const apiBaseUrl = (
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

function StatusBadge({ status }: { status: string }) {
  const normalized = status.toLowerCase();

  let styles = "bg-gray-100 text-gray-700";

  if (
    normalized === "likely_ok" ||
    normalized === "accepted" ||
    normalized === "completed"
  ) {
    styles = "bg-green-100 text-green-800";
  } else if (
    normalized === "risky" ||
    normalized === "pending" ||
    normalized === "awaiting_confirmation" ||
    normalized === "awaiting_response"
  ) {
    styles = "bg-yellow-100 text-yellow-800";
  } else if (
    normalized === "do_not_donate" ||
    normalized === "declined" ||
    normalized === "no_available_receivers"
  ) {
    styles = "bg-red-100 text-red-800";
  }

  return (
    <span
      className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${styles}`}
    >
      {status.replaceAll("_", " ")}
    </span>
  );
}

export default function DonationForm() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<DonationResult | null>(null);

  const [receiverScenario, setReceiverScenario] =
    useState<ReceiverScenario>("pending");

  const [formData, setFormData] = useState({
    food_name: "",
    quantity: 100,
    cooked_at: "",
    storage_method: "hot_held",
    storage_temperature_c: "65",
    pickup_deadline: "",
    donor_location: "Muzaffarabad",
    donor_latitude: "34.3700",
    donor_longitude: "73.4700",
    description: "",
  });

  function updateField(
    field: keyof typeof formData,
    value: string | number
  ) {
    setFormData((previous) => ({
      ...previous,
      [field]: value,
    }));
  }

  function getSimulatedResponses(): Record<
    number,
    "accepted" | "declined" | "pending"
  > {
    switch (receiverScenario) {
      case "first_accepts":
        return {
          1: "accepted",
        };

      case "fallback":
        return {
          1: "declined",
          2: "declined",
          3: "accepted",
        };

      case "all_decline":
        return {
          1: "declined",
          2: "declined",
          3: "declined",
        };

      case "pending":
      default:
        return {};
    }
  }

  const scenarioLabels: Record<ReceiverScenario, string> = {
    pending: "Pending — no response yet",
    first_accepts: "First receiver accepts",
    fallback: "First and second decline, third accepts",
    all_decline: "All three receivers decline",
  };

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      if (!formData.cooked_at || !formData.pickup_deadline) {
        throw new Error(
          "Please enter both cooking time and pickup deadline."
        );
      }

      const payload = {
        food_name: formData.food_name,
        quantity: Number(formData.quantity),
        cooked_at: new Date(formData.cooked_at).toISOString(),
        storage_method: formData.storage_method,
        storage_temperature_c:
          formData.storage_temperature_c.trim() === ""
            ? null
            : Number(formData.storage_temperature_c),
        pickup_deadline: new Date(
          formData.pickup_deadline
        ).toISOString(),
        donor_location: formData.donor_location,
        donor_latitude: Number(formData.donor_latitude),
        donor_longitude: Number(formData.donor_longitude),
        description: formData.description,
        simulated_receiver_responses: getSimulatedResponses(),
      };

      const response = await fetch(`${apiBaseUrl}/donations/process`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        const detail = data.detail;

        if (Array.isArray(detail)) {
          throw new Error(
            detail
              .map((item: { msg?: string }) => item.msg)
              .join(", ")
          );
        }

        throw new Error(
          typeof detail === "string"
            ? detail
            : "Unable to process donation. Please check your information."
        );
      }

      setResult(data as DonationResult);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl">
      <div className="grid items-start gap-8 lg:grid-cols-[1fr_0.85fr]">

        {/* Donation Form */}
        <div
          id="donation-form"
          className="rounded-3xl border border-[#dce7d8] bg-white p-6 shadow-xl shadow-[#254d32]/5 sm:p-9"
        >
          <div className="mb-8">
            <span className="text-xs font-bold uppercase tracking-[0.16em] text-[#6b9b63]">
              Donation details
            </span>

            <h3 className="mt-3 text-2xl font-bold">
              Tell us about your food
            </h3>

            <p className="mt-2 text-sm leading-6 text-[#7b897d]">
              Enter accurate information so the system can assess the
              donation.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">

            {/* Food name */}
            <div>
              <label
                htmlFor="food_name"
                className="mb-2 block text-sm font-semibold"
              >
                Food name *
              </label>

              <input
                id="food_name"
                required
                minLength={2}
                value={formData.food_name}
                onChange={(e) =>
                  updateField("food_name", e.target.value)
                }
                placeholder="e.g. Chicken biryani"
                className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none transition focus:border-[#6b9b63] focus:ring-2 focus:ring-[#6b9b63]/10"
              />
            </div>

            {/* Quantity and storage method */}
            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="quantity"
                  className="mb-2 block text-sm font-semibold"
                >
                  Quantity (servings) *
                </label>

                <input
                  id="quantity"
                  required
                  type="number"
                  min="1"
                  value={formData.quantity}
                  onChange={(e) =>
                    updateField("quantity", Number(e.target.value))
                  }
                  className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
                />
              </div>

              <div>
                <label
                  htmlFor="storage_method"
                  className="mb-2 block text-sm font-semibold"
                >
                  Storage method *
                </label>

                <select
                  id="storage_method"
                  value={formData.storage_method}
                  onChange={(e) =>
                    updateField("storage_method", e.target.value)
                  }
                  className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
                >
                  <option value="hot_held">Hot held</option>
                  <option value="refrigerated">Refrigerated</option>
                  <option value="room_temperature">
                    Room temperature
                  </option>
                  <option value="unknown">Unknown</option>
                </select>
              </div>
            </div>

            {/* Storage temperature */}
            <div>
              <label
                htmlFor="storage_temperature_c"
                className="mb-2 block text-sm font-semibold"
              >
                Storage temperature (°C)
              </label>

              <input
                id="storage_temperature_c"
                type="number"
                step="0.1"
                value={formData.storage_temperature_c}
                onChange={(e) =>
                  updateField("storage_temperature_c", e.target.value)
                }
                placeholder="e.g. 65"
                className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
              />
            </div>

            {/* Cooking time and pickup deadline */}
            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="cooked_at"
                  className="mb-2 block text-sm font-semibold"
                >
                  Cooked at *
                </label>

                <input
                  id="cooked_at"
                  type="datetime-local"
                  required
                  value={formData.cooked_at}
                  onChange={(e) =>
                    updateField("cooked_at", e.target.value)
                  }
                  className="w-full min-w-0 rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-3 py-3 text-sm outline-none focus:border-[#6b9b63]"
                />
              </div>

              <div>
                <label
                  htmlFor="pickup_deadline"
                  className="mb-2 block text-sm font-semibold"
                >
                  Pickup deadline *
                </label>

                <input
                  id="pickup_deadline"
                  type="datetime-local"
                  required
                  value={formData.pickup_deadline}
                  onChange={(e) =>
                    updateField("pickup_deadline", e.target.value)
                  }
                  className="w-full min-w-0 rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-3 py-3 text-sm outline-none focus:border-[#6b9b63]"
                />
              </div>
            </div>

            {/* Donor location */}
            <div>
              <label
                htmlFor="donor_location"
                className="mb-2 block text-sm font-semibold"
              >
                Donor location *
              </label>

              <input
                id="donor_location"
                required
                minLength={2}
                value={formData.donor_location}
                onChange={(e) =>
                  updateField("donor_location", e.target.value)
                }
                placeholder="e.g. Muzaffarabad"
                className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
              />
            </div>

            {/* Coordinates */}
            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="donor_latitude"
                  className="mb-2 block text-sm font-semibold"
                >
                  Latitude *
                </label>

                <input
                  id="donor_latitude"
                  required
                  type="number"
                  step="any"
                  value={formData.donor_latitude}
                  onChange={(e) =>
                    updateField("donor_latitude", e.target.value)
                  }
                  className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
                />
              </div>

              <div>
                <label
                  htmlFor="donor_longitude"
                  className="mb-2 block text-sm font-semibold"
                >
                  Longitude *
                </label>

                <input
                  id="donor_longitude"
                  required
                  type="number"
                  step="any"
                  value={formData.donor_longitude}
                  onChange={(e) =>
                    updateField("donor_longitude", e.target.value)
                  }
                  className="w-full rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
                />
              </div>
            </div>

            {/* Additional information */}
            <div>
              <label
                htmlFor="description"
                className="mb-2 block text-sm font-semibold"
              >
                Additional information
              </label>

              <textarea
                id="description"
                rows={3}
                value={formData.description}
                onChange={(e) =>
                  updateField("description", e.target.value)
                }
                placeholder="Add any useful information about the food..."
                className="w-full resize-y rounded-xl border border-[#dce5d9] bg-[#fbfcfa] px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
              />
            </div>

            {/* Demo receiver response simulation */}
            <div className="rounded-2xl border border-dashed border-[#b9ceb5] bg-[#f7faf5] p-5">
              <div className="flex items-center gap-2">
                <span className="text-xl">🧪</span>

                <label
                  htmlFor="receiver_scenario"
                  className="text-sm font-bold text-[#245c3e]"
                >
                  Demo receiver response (simulation)
                </label>
              </div>

              <p className="mt-2 text-xs leading-5 text-[#758176]">
                Choose a scenario to test how the agent handles receiver
                decisions. These responses are simulated and are not real
                NGO decisions.
              </p>

              <select
                id="receiver_scenario"
                value={receiverScenario}
                onChange={(e) =>
                  setReceiverScenario(e.target.value as ReceiverScenario)
                }
                className="mt-4 w-full rounded-xl border border-[#dce5d9] bg-white px-4 py-3 text-sm outline-none focus:border-[#6b9b63]"
              >
                <option value="pending">
                  Pending — no response yet
                </option>

                <option value="first_accepts">
                  First receiver accepts
                </option>

                <option value="fallback">
                  First and second decline, third accepts
                </option>

                <option value="all_decline">
                  All three receivers decline
                </option>
              </select>

              {/* Visible scenario debugging */}
              <div
                aria-live="polite"
                className="mt-4 rounded-xl border border-[#dce7d8] bg-white p-4"
              >
                <p className="text-xs font-bold uppercase tracking-wide text-[#758176]">
                  Current selection
                </p>

                <p className="mt-2 text-sm font-bold text-[#245c3e]">
                  {scenarioLabels[receiverScenario]}
                </p>

                <p className="mt-3 text-xs font-semibold text-[#758176]">
                  Simulated responses being prepared:
                </p>

                <pre className="mt-2 overflow-x-auto rounded-lg bg-[#f5f8f2] p-3 text-xs text-[#245c3e]">
                  {JSON.stringify(getSimulatedResponses(), null, 2)}
                </pre>
              </div>

              {receiverScenario === "fallback" && (
                <p className="mt-3 text-xs font-medium leading-5 text-[#47744c]">
                  Expected demo: Community Kitchen A declines, Local Shelter
                  B declines, then Community Center C accepts.
                </p>
              )}

              {receiverScenario === "all_decline" && (
                <p className="mt-3 text-xs font-medium leading-5 text-[#47744c]">
                  Expected demo: all three receivers decline, so no receiver
                  is available.
                </p>
              )}
            </div>

            {/* Error */}
            {error && (
              <div
                role="alert"
                className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
              >
                {error}
              </div>
            )}

            {/* Submit */}
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-full bg-[#245c3e] px-6 py-4 text-sm font-bold text-white shadow-lg shadow-[#245c3e]/10 transition hover:bg-[#19472e] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading
                ? "AI agent is processing..."
                : "Process donation →"}
            </button>

            <p className="text-center text-xs leading-5 text-[#8a968b]">
              This system provides a preliminary rule-based food safety
              assessment. It does not replace professional food safety
              inspection.
            </p>
          </form>
        </div>

        {/* Information panel */}
        <div className="space-y-5">
          <div className="rounded-3xl bg-[#245c3e] p-7 text-white sm:p-8">
            <span className="text-xs font-bold uppercase tracking-[0.16em] text-white/60">
              Intelligent workflow
            </span>

            <h3 className="mt-4 text-2xl font-bold leading-snug">
              Your donation, evaluated through an AI-powered process.
            </h3>

            <p className="mt-4 text-sm leading-7 text-white/70">
              LeftoverLink uses a LangGraph-based agent workflow to
              coordinate safety assessment, receiver matching and response
              handling.
            </p>

            <div className="mt-7 space-y-4">
              {[
                "Food safety assessment",
                "Nearby receiver identification",
                "Receiver response handling",
                "Pickup status evaluation",
              ].map((item, index) => (
                <div key={item} className="flex items-center gap-3">
                  <span className="flex h-7 w-7 items-center justify-center rounded-full bg-white/15 text-xs font-bold">
                    {index + 1}
                  </span>

                  <span className="text-sm text-white/90">{item}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-3xl border border-[#dce7d8] bg-white p-7">
            <div className="flex items-center gap-3">
              <span className="text-2xl">🌱</span>
              <h3 className="font-bold">Why it matters</h3>
            </div>

            <p className="mt-3 text-sm leading-7 text-[#758176]">
              Good food can be wasted while nearby communities need support.
              LeftoverLink aims to make surplus food coordination more
              organized and intelligent.
            </p>
          </div>

          <div className="rounded-3xl border border-[#dce7d8] bg-white p-7">
            <p className="text-sm font-bold">
              Please provide accurate details
            </p>

            <p className="mt-2 text-sm leading-7 text-[#758176]">
              Food condition, storage information and cooking time are
              important inputs for the preliminary assessment.
            </p>
          </div>
        </div>
      </div>

      {/* Results */}
      {result && (
        <section
          aria-live="polite"
          className="mt-10 rounded-3xl border border-[#dce7d8] bg-white p-6 shadow-xl shadow-[#254d32]/5 sm:p-9"
        >
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <span className="text-xs font-bold uppercase tracking-[0.16em] text-[#6b9b63]">
                Workflow results
              </span>

              <h3 className="mt-3 text-2xl font-bold">
                Donation assessment
              </h3>

              <p className="mt-2 text-sm text-[#758176]">
                Results for {result.food_name}
              </p>
            </div>

            <StatusBadge status={result.safety_status} />
          </div>

          {/* Safety */}
          <div className="mt-8 rounded-2xl bg-[#f5f8f2] p-6">
            <h4 className="font-bold">
              1. Food safety assessment
            </h4>

            <div className="mt-3">
              <StatusBadge status={result.safety_status} />
            </div>

            {result.safety_reasons?.length > 0 && (
              <ul className="mt-4 list-disc space-y-2 pl-5 text-sm leading-6 text-[#657568]">
                {result.safety_reasons.map((reason, index) => (
                  <li key={index}>{reason}</li>
                ))}
              </ul>
            )}
          </div>

          {/* Receivers */}
          <div className="mt-6">
            <h4 className="font-bold">
              2. Matched receivers
            </h4>

            {result.matched_receivers?.length > 0 ? (
              <div className="mt-4 grid gap-4 md:grid-cols-2">
                {result.matched_receivers.map((receiver) => (
                  <div
                    key={receiver.receiver_id}
                    className="rounded-2xl border border-[#e1e9de] p-5"
                  >
                    <h5 className="font-bold">
                      {receiver.name}
                    </h5>

                    <div className="mt-3 flex flex-wrap gap-3 text-xs text-[#748276]">
                      <span>
                        📍 {receiver.distance_km} km away
                      </span>

                      <span>
                        ♡ {receiver.capacity_servings} servings capacity
                      </span>
                    </div>

                    <p className="mt-3 text-sm leading-6 text-[#758176]">
                      {receiver.reason}
                    </p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="mt-3 text-sm text-[#758176]">
                No suitable receivers were identified in this workflow.
              </p>
            )}
          </div>

          {/* Receiver selection */}
          <div className="mt-7 rounded-2xl border border-[#e1e9de] p-6">
            <h4 className="font-bold">
              3. Receiver selection
            </h4>

            <p className="mt-3 text-sm text-[#758176]">
              Selected receiver:{" "}
              <strong className="text-[#193b2b]">
                {result.selected_receiver || "No receiver selected"}
              </strong>
            </p>

            {result.receiver_request_status && (
              <div className="mt-3">
                <StatusBadge status={result.receiver_request_status} />
              </div>
            )}

            {result.receiver_responses?.length > 0 && (
              <div className="mt-5 space-y-3">
                {result.receiver_responses.map((response, index) => (
                  <div
                    key={`${response.receiver_id}-${index}`}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-[#f7f9f5] p-4"
                  >
                    <span className="text-sm font-semibold">
                      {response.receiver}
                    </span>

                    <StatusBadge status={response.response} />
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Pickup */}
          <div className="mt-6 rounded-2xl border border-[#e1e9de] p-6">
            <h4 className="font-bold">
              4. Pickup status
            </h4>

            <div className="mt-3">
              <StatusBadge
                status={result.pickup_status || "not_scheduled"}
              />
            </div>

            <p className="mt-3 text-sm leading-6 text-[#758176]">
              A workflow status does not confirm a real-world pickup.
              Actual collection must be coordinated with the receiver.
            </p>
          </div>

          {/* AI explanation */}
          {result.agent_response && (
            <div className="mt-6 rounded-2xl bg-[#f5f8f2] p-6">
              <div className="flex items-center gap-3">
                <span className="text-2xl">🤖</span>

                <h4 className="font-bold">
                  AI agent explanation
                </h4>
              </div>

              <div className="prose prose-sm mt-5 max-w-none prose-headings:text-[#193b2b] prose-p:text-[#657568] prose-li:text-[#657568] prose-strong:text-[#193b2b]">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {result.agent_response}
                </ReactMarkdown>
              </div>
            </div>
          )}

          {/* Submit another donation */}
          <div className="mt-7 flex flex-wrap items-center justify-between gap-4 border-t border-[#e5ebe1] pt-6">
            <p className="text-xs text-[#849185]">
              Workflow completed. Check all results before coordinating
              collection.
            </p>

            <button
              type="button"
              onClick={() => {
                setResult(null);
                setError("");

                document
                  .getElementById("donation-form")
                  ?.scrollIntoView({ behavior: "smooth" });
              }}
              className="rounded-full border border-[#cbd9cb] px-5 py-3 text-sm font-semibold text-[#345b40] transition hover:bg-[#edf4eb]"
            >
              Submit another donation
            </button>
          </div>
        </section>
      )}
    </div>
  );
}
