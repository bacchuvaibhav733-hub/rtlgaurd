# LinkedIn Optimization — RTLGuard

## Project card

**RTLGuard — AI-assisted hardware trojan detection for FPGA designs**
*Open source · MIT · Python + Verilog · 2026*

Detect malicious implants in RTL before they hit your FPGA bitstream.
End-to-end ML pipeline: parses Verilog, extracts 46 structural /
behavioral / security features, trains scikit-learn classifiers, and
generates human + machine-readable reports (Markdown / JSON / SARIF).
Gradient Boosting reaches 0.88 F1 (+/- 0.08) on 5-fold CV across a
balanced 9-design x 8-trojan-family corpus of 72 samples.

GitHub: github.com/&lt;your-username&gt;/rtlguard

## Project description (for GitHub "About" sidebar)

> 🛡️ **RTLGuard** is an open-source AI-assisted hardware-trojan
> detection framework for Verilog/FPGA designs. It parses RTL,
> extracts 46 features, and trains ML classifiers (scikit-learn)
> that reach **0.88 F1 (+/- 0.08)** on 5-fold cross-validation
> across a balanced corpus of 9 reference designs and 8 trojan
> families. Includes 42 unit tests, GitHub Actions CI, Docker,
> MkDocs, and SARIF output for GitHub code-scanning. MIT licensed.

## LinkedIn post (announce the project)

> I just open-sourced **RTLGuard** — an AI-assisted hardware
> trojan detection framework for FPGA designs. 🛡️
>
> Hardware trojans are an under-discussed risk in the open-source
> hardware ecosystem. RTLGuard tackles the problem with a 4-stage
> ML pipeline: parse Verilog → extract 46 features → train
> classifiers → generate reports (Markdown / JSON / SARIF).
>
> A few highlights:
>
> 🔬 9 reference Verilog designs (AES, UART, FIFO, PicoRV32 subset,
> ALU, register file, counter, etc.) and 8 catalog-driven trojan
> families
>
> 📊 Gradient Boosting reaches **0.88 F1 (+/- 0.08)** on 5-fold
> cross-validation
>
> 🧪 42 unit tests, 5 GitHub Actions workflows, Docker
>
> 📚 MkDocs documentation, SARIF output for GitHub code-scanning
>
> The whole pipeline reproduces in one command (`make pipeline`)
> and runs in under a minute on a laptop.
>
> If you're hiring for **FPGA, VLSI, hardware security, or
> ML-for-EDA** roles and want to see reproducible engineering work,
> check it out: github.com/&lt;your-username&gt;/rtlguard
>
> Would love feedback from anyone working at the intersection of
> AI and chip design. #FPGA #HardwareSecurity #ML #OpenSource
> #MachineLearning #EDA

## Project description (for portfolio / personal site)

> RTLGuard is my open-source attempt to apply machine learning to
> hardware security. The framework parses any Verilog or
> SystemVerilog design, extracts dozens of structural, behavioral,
> and security-relevant features, and trains classifiers to flag
> likely trojans. The codebase is the result of months of
> end-to-end engineering: a reproducible pipeline, 42 unit tests,
> CI/CD, documentation, and example reports. The project sits at
> the intersection of my three interests — FPGA design, hardware
> security, and AI-assisted EDA tools — and showcases what
> reproducible, recruiter-grade open-source engineering looks like.

## Technical summary (1 paragraph)

> RTLGuard is a Python + scikit-learn framework for classifying
> Verilog/SystemVerilog designs as benign or trojan-bearing. The
> parser uses pyverilog when available and falls back to a
> lightweight regex AST. The feature extractor produces a flat
> vector of 46 structural, behavioral, and security metrics
> (port counts, FSM depth, trigger/payload keyword frequency,
> rare-signal entropy, X/Z assignments). A trojan catalog of 8
> families (always-on, counter-trigger, sensor-trigger,
> combinational magic, payload leakage, DoS, functional change,
> performance throttling) drives a deterministic synthetic
> injector. Four classifiers are benchmarked: Logistic Regression,
> Random Forest, Gradient Boosting, and a small MLP. The best
> (Gradient Boosting) reaches 0.88 F1 (+/- 0.08) on 5-fold CV.
> Reports are emitted in Markdown, JSON, and SARIF for direct
> ingestion by GitHub code-scanning.

## Portfolio summary (for the "Projects" page)

| Field | Value |
|---|---|
| Title | RTLGuard — AI-assisted hardware trojan detection |
| Role | Sole author and maintainer |
| Stack | Python, scikit-learn, pyverilog, Verilog, GitHub Actions, Docker, MkDocs |
| Year | 2026 |
| License | MIT |
| Link | github.com/&lt;your-username&gt;/rtlguard |
| Impact | Reproducible 4-stage ML pipeline; 42 tests; 5 CI workflows; MIT-licensed |
