## Step 1 — Wrote System Analysis and Design document for F1-Strategy-Sim

- Created `docs/SYSTEM_ANALYSIS_DESIGN.md` (replaced Nexus Stats template content)
- Based on the structure of the Nexus Stats reference document, adapted to the F1-Strategy-Sim project
- Sections included:
  - **2.1 Functional Requirements** — 10 FRs covering: data ingestion (FastF1), lap time prediction (XGBoost), strategy simulation, rankings, telemetry, AI recommendations, REST API, React frontend, auth, and admin
  - **2.2 Non-Functional Requirements** — 13 NFRs grouped by Performance, Reliability, Security, and Maintainability
  - **2.3 Use Case Diagram** — Mermaid graph with 5 actors (Guest, Registered User, Admin, Scheduler, System) and 21 use cases organized into 5 subgraphs
  - **2.4 Detailed Use Case Specifications** — All 21 UCs, each with a Mermaid sequence diagram and a structured use case description table
- Use cases cover: Predict Lap Time, Simulate Race Strategy, View Rankings (Driver/Constructor), Telemetry Analysis, Pit/Tire Recommendations, Register, Login, Logout, Monitor Health, Trigger Data Sync, Trigger Model Retrain, Scheduled Sync, Fetch F1 Session Data, Process & Persist Telemetry, Lap Time Inference, Strategy Simulation, Pit Window Optimization, Feature Engineering, and two filter use cases
- Why: Required for the graduation project academic submission; modeled on provided reference document format
