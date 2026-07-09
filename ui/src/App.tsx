import { invoke } from "@tauri-apps/api/core";
import { useMemo, useState } from "react";

type RouterResult = {
  active_triggers?: string[];
  trigger_details?: Array<{ name: string; reason: string; effects?: Record<string, unknown> }>;
  clinical_risk_burden?: number;
  evidence_confidence?: number;
  exception_burden?: number;
  route?: string;
  route_details?: {
    matched_rule?: string;
    rationale?: string;
    deciding_conditions?: unknown[];
    route_thresholds?: unknown[];
  };
  audit_flags?: string[];
  missing_core_fields?: string[];
  safety_boundary?: string;
  not_a_diagnosis?: boolean;
};

const exampleCase = {
  age: 67,
  sex: "female",
  smoking_status: "former",
  pack_years: 35,
  prior_cancer: false,
  immunosuppression: false,
  nodule_size_mm: 8,
  nodule_type: "part_solid",
  solid_component_mm: 4,
  location: "right_upper_lobe",
  growth_status: "new",
  prior_imaging_available: true,
  ct_quality: "adequate",
  morphology: ["part_solid"],
  missing_fields: []
};

function parseJson<T>(value: string): T | null {
  try {
    return JSON.parse(value) as T;
  } catch {
    return null;
  }
}

function listText(values: unknown[] | undefined, empty = "none") {
  if (!values?.length) {
    return empty;
  }
  return values.map(formatValue).join(", ");
}

function formatValue(value: unknown) {
  if (value && typeof value === "object") {
    return JSON.stringify(value);
  }
  return String(value);
}

function fieldValue(payload: Record<string, unknown> | null, key: string) {
  const value = payload?.[key];
  if (Array.isArray(value)) {
    return listText(value);
  }
  if (value === undefined || value === null || value === "") {
    return "missing";
  }
  return String(value);
}

export default function App() {
  const [input, setInput] = useState(JSON.stringify(exampleCase, null, 2));
  const [output, setOutput] = useState("");
  const [busy, setBusy] = useState(false);

  const inputPayload = useMemo(() => parseJson<Record<string, unknown>>(input), [input]);
  const result = useMemo(() => parseJson<RouterResult>(output), [output]);
  const route = result?.route ?? "not routed";
  const flags = result?.audit_flags ?? [];
  const triggerDetails = result?.trigger_details ?? [];
  const hasError = Boolean(output && !result);

  async function runRoute() {
    setBusy(true);
    setOutput("");
    try {
      JSON.parse(input);
      const routed = await invoke<string>("route_case_json", { input });
      setOutput(routed);
    } catch (error) {
      setOutput(String(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="shell">
      <section className="topbar">
        <div>
          <h1>Nodule Integral Router</h1>
          <p>Research sandbox, not clinical decision support</p>
        </div>
        <button onClick={runRoute} disabled={busy}>
          {busy ? "Routing" : "Route case"}
        </button>
      </section>

      <section className="workspace">
        <section className="pane inputPane">
          <div className="paneHeader">
            <span>Case JSON</span>
            <strong>{inputPayload ? "valid JSON" : "input error"}</strong>
          </div>
          <textarea value={input} onChange={(event) => setInput(event.target.value)} />
          <section className="summaryBand">
            <h2>Input Summary</h2>
            <dl className="summaryGrid">
              <div>
                <dt>Age</dt>
                <dd>{fieldValue(inputPayload, "age")}</dd>
              </div>
              <div>
                <dt>Type</dt>
                <dd>{fieldValue(inputPayload, "nodule_type")}</dd>
              </div>
              <div>
                <dt>Size</dt>
                <dd>{fieldValue(inputPayload, "nodule_size_mm")} mm</dd>
              </div>
              <div>
                <dt>Growth</dt>
                <dd>{fieldValue(inputPayload, "growth_status")}</dd>
              </div>
              <div>
                <dt>CT Quality</dt>
                <dd>{fieldValue(inputPayload, "ct_quality")}</dd>
              </div>
              <div>
                <dt>Missing Fields</dt>
                <dd>{fieldValue(inputPayload, "missing_fields")}</dd>
              </div>
            </dl>
          </section>
        </section>

        <section className="pane outputPane">
          <div className="paneHeader">
            <span>Route</span>
            <strong>{route}</strong>
          </div>

          <section className="noticeLine">
            <span>{result?.safety_boundary ?? "research_sandbox_not_diagnostic"}</span>
            <span>{result?.not_a_diagnosis === true ? "not_a_diagnosis: true" : "pending"}</span>
          </section>

          {hasError ? (
            <pre className="errorBox">{output}</pre>
          ) : (
            <>
              <dl className="metricGrid">
                <div>
                  <dt>Clinical Burden</dt>
                  <dd>{result?.clinical_risk_burden ?? "-"}</dd>
                </div>
                <div>
                  <dt>Evidence Confidence</dt>
                  <dd>{result?.evidence_confidence ?? "-"}</dd>
                </div>
                <div>
                  <dt>Exception Burden</dt>
                  <dd>{result?.exception_burden ?? "-"}</dd>
                </div>
              </dl>

              <section className="auditSection">
                <h2>Active Triggers</h2>
                <div className="rows">
                  {triggerDetails.length ? (
                    triggerDetails.map((trigger) => (
                      <div className="row" key={trigger.name}>
                        <strong>{trigger.name}</strong>
                        <span>{trigger.reason}</span>
                      </div>
                    ))
                  ) : (
                    <div className="row muted">none</div>
                  )}
                </div>
              </section>

              <section className="auditSection">
                <h2>Audit Flags</h2>
                <div className="tagRow">
                  {flags.length ? flags.map((flag) => <span key={flag}>{flag}</span>) : <span>none</span>}
                </div>
              </section>

              <section className="auditSection">
                <h2>Route Details</h2>
                <dl className="detailList">
                  <div>
                    <dt>Matched Rule</dt>
                    <dd>{result?.route_details?.matched_rule ?? "-"}</dd>
                  </div>
                  <div>
                    <dt>Route Thresholds</dt>
                    <dd>{listText(result?.route_details?.route_thresholds)}</dd>
                  </div>
                  <div>
                    <dt>Deciding Conditions</dt>
                    <dd>{listText(result?.route_details?.deciding_conditions)}</dd>
                  </div>
                </dl>
              </section>

              <section className="auditSection rawJson">
                <h2>Audit JSON</h2>
                <pre>{output || "{}"}</pre>
              </section>
            </>
          )}
        </section>
      </section>
    </main>
  );
}
