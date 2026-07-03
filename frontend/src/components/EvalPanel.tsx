import { useState } from "react";
import { compareRetrievers, runMiniEval } from "../api/client";

export function EvalPanel() {
  const [output, setOutput] = useState<unknown>(null);

  return (
    <section className="panel eval-panel">
      <div className="panel-header">
        <h2>Evaluation</h2>
        <div className="button-row">
          <button onClick={async () => setOutput(await runMiniEval())}>Run mini eval</button>
          <button onClick={async () => setOutput(await compareRetrievers())}>Compare retrievers</button>
        </div>
      </div>
      <pre>{output ? JSON.stringify(output, null, 2) : "Evaluation output will appear here."}</pre>
    </section>
  );
}
