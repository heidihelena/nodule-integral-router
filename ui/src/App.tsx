import { invoke } from "@tauri-apps/api/core";
import { useMemo, useState } from "react";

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

export default function App() {
  const [input, setInput] = useState(JSON.stringify(exampleCase, null, 2));
  const [output, setOutput] = useState("");
  const [busy, setBusy] = useState(false);

  const route = useMemo(() => {
    try {
      const parsed = JSON.parse(output);
      return parsed.route ?? "not routed";
    } catch {
      return "not routed";
    }
  }, [output]);

  async function runRoute() {
    setBusy(true);
    setOutput("");
    try {
      JSON.parse(input);
      const result = await invoke<string>("route_case_json", { input });
      setOutput(result);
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
          <p>research_sandbox_not_diagnostic</p>
        </div>
        <button onClick={runRoute} disabled={busy}>
          {busy ? "Routing" : "Route"}
        </button>
      </section>

      <section className="workspace">
        <label className="pane">
          <span>Case JSON</span>
          <textarea value={input} onChange={(event) => setInput(event.target.value)} />
        </label>

        <section className="pane">
          <div className="resultHeader">
            <span>Result</span>
            <strong>{route}</strong>
          </div>
          <pre>{output || "{}"}</pre>
        </section>
      </section>
    </main>
  );
}
