<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=26&duration=3200&pause=1000&color=10B981&center=true&vCenter=true&width=820&lines=ATS+Resume+Forge+%E2%80%94+AI+LaTeX+Tailoring+Engine;Verified+Truth+Guardrails+%E2%80%A2+Zero+Hallucination;Guaranteed+1-Page+Single-Column+ATS+PDF+via+Tectonic" alt="Typing SVG" />

<br/>

[![Live API & Web UI](https://img.shields.io/badge/LIVE_SERVICE-Render_Docker-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://ats-resume-forge.onrender.com/)
[![Live Job Portal](https://img.shields.io/badge/CAREER_PORTAL-Netlify_UI-00C7B7?style=for-the-badge&logo=netlify&logoColor=white)](https://nishant-job-portal.netlify.app/)
[![Telegram Bot](https://img.shields.io/badge/TELEGRAM_BOT-@nishant__sniper__bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/nishant_sniper_bot)
[![Compiler](https://img.shields.io/badge/COMPILER-Tectonic_XeLaTeX-008080?style=for-the-badge&logo=latex&logoColor=white)](#key-capabilities--technical-highlights)
[![Status](https://img.shields.io/badge/STATUS-1--Page_Guaranteed-10B981?style=for-the-badge)](#real-world-impact)

<br/>

![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini_2.5_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)

</div>

---

## Project Vision

Generic static resumes fail automated Applicant Tracking Systems (ATS) because they lack alignment with the specific domain vocabulary and technical stack of each Job Description (JD). Conversely, unconstrained LLM resume builders often hallucinate unlearned skills, break LaTeX syntax with unescaped symbols, or overflow onto two pages. **ATS Resume Forge** solves this by combining **Verified Truth Guardrails**, **role-aware AI/deterministic tailoring**, **safe LaTeX block injection**, and **Tectonic XeLaTeX compilation** into a containerized cloud API that guarantees a crisp, single-column, **1-page ATS-optimized PDF** on every request.

---

## Key Capabilities & Technical Highlights

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🛡️ Verified Truth Guardrails</h3>
      <ul>
        <li><b>Single Source of Truth:</b> Grounds every tailored resume strictly in verified candidate records—never inventing fake metrics or experience.</li>
        <li><b>Strict 6-Project Allowlist:</b> Selects and ranks the top 3 relevant flagship projects (LifeOps AI v2.0, FraudLens AI, IntellectPDF, VoyageAI, Automated Attendance System, Sanchari).</li>
        <li><b>Skill &amp; Rank Integrity:</b> Enforces verified stack selection and frames competitive achievements accurately by national percentile.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🧠 Dual-Mode Tailoring Intelligence</h3>
      <ul>
        <li><b>AI + Deterministic Fallback:</b> Uses <b>Gemini 2.5 Flash</b> / <b>Groq Llama 3.3 70B</b> with an instant deterministic keyword-scoring fallback for 100% uptime.</li>
        <li><b>Role-Track Adaptation:</b> Dynamically tailors summary and certifications across <b>Backend / SDE</b>, <b>AI / ML / GenAI</b>, <b>InfoSec / Cloud</b>, and <b>Analyst / Support</b> tracks.</li>
        <li><b>Before vs. After ATS Scoring:</b> Computes exact keyword match uplift and highlights matched terms inside LaTeX bullets.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📄 Safe LaTeX &amp; 1-Page Auto-Fit</h3>
      <ul>
        <li><b>10-Symbol Sanitization:</b> Escapes all special LaTeX metacharacters (<code>&amp; % $ # _ { } ~ ^ \</code>) before compilation so builds never crash.</li>
        <li><b>Modular Marker Injection:</b> Updates only Summary, Skills, Projects, and Certifications blocks while preserving exact Overleaf margins and clickable hyperlinks.</li>
        <li><b>Programmatic 1-Page Enforcement:</b> Verifies compiled page count via <code>pypdf</code> and triggers a compact-spacing recompile automatically if &gt;1 page.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>☁️ Cloud API &amp; Interactive Studio</h3>
      <ul>
        <li><b>RESTful PDF Streaming:</b> Exposes a secret-protected API endpoint consumed directly by the Netlify Career Command Center for 1-click PDF downloads.</li>
        <li><b>Interactive Web Workbench:</b> Includes live Before/After ATS score gauges, matched/missing keyword pills, LaTeX source preview, and tailoring history.</li>
        <li><b>Containerized Reliability:</b> Packaged in a lightweight Docker image with Tectonic XeLaTeX pre-bundled on Render.</li>
      </ul>
    </td>
  </tr>
</table>

---

## Ecosystem Architecture

```mermaid
flowchart LR
    A["Career Command Center<br/>Netlify UI"] -->|POST Job Title, Company & JD| B["ATS Resume Forge API<br/>Render Docker • FastAPI"]
    B -->|Validate Secret & Track| C["Dual-Mode Tailoring Engine<br/>Gemini 2.5 / Groq / Fallback"]
    D["Verified Candidate Profile<br/>6-Project Allowlist & Skills"] --> C
    C -->|Sanitized Blocks| E["Safe LaTeX Builder<br/>10-Symbol Escape & Injection"]
    E -->|XeLaTeX Compile| F["Tectonic Engine<br/>Single-Column PDF"]
    F -->|Page Count Check| G{"pypdf == 1 Page?"}
    G -->|Yes| H["Stream 1-Page ATS PDF<br/>Nishant_Raj_Company_Role.pdf"]
    G -->|No| I["Compact Fallback Pass<br/>2 Bullets/Proj + Tight Spacing"]
    I --> F
```

---

## Real-World Impact

- **94%–100% ATS Keyword Alignment:** Lifts keyword match coverage from 58%–68% (generic base resume) to **94%–100%** across Backend/SDE, AI/ML, InfoSec, and Business Analyst tracks without fabricating a single skill.
- **1–2 Second Warm Compilation:** Delivers publication-grade, parser-friendly XeLaTeX PDFs on demand directly from the live job dashboard.
- **Zero-Crash Production Stability:** Eliminates LaTeX syntax errors and multi-page overflows programmatically.

---

## Live Ecosystem Cross-Links

| Component | Purpose | Live Endpoint / Repository |
| :--- | :--- | :--- |
| **Career Command Center (UI)** | Interactive job dashboard, filters &amp; tracker | [nishant-job-portal.netlify.app](https://nishant-job-portal.netlify.app/) |
| **ATS Resume Forge (API)** | On-demand 1-page LaTeX resume compiler | [ats-resume-forge.onrender.com](https://ats-resume-forge.onrender.com/) |
| **Telegram Alert Bot** | Real-time mobile push notifications | `@nishant_sniper_bot` |
| **Repo 1 — Job Sniper Agent** | Multi-portal discovery &amp; 2-hop resolver | [github.com/thenishantraj/job-sniper-agent](https://github.com/thenishantraj/job-sniper-agent) |
| **Repo 2 — ATS Resume Forge** | FastAPI + Gemini + Tectonic PDF engine | [github.com/thenishantraj/ats-resume-forge](https://github.com/thenishantraj/ats-resume-forge) |
| **Repo 3 — Job Portal UI** | Zero-build Netlify dashboard frontend | [github.com/thenishantraj/job-portal-ui](https://github.com/thenishantraj/job-portal-ui) |

---

<div align="center">

### Developed By Nishant Raj

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Nishant_Raj-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/nishant-raj-82972b208/)
[![GitHub](https://img.shields.io/badge/GitHub-thenishantraj-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/thenishantraj)
[![Email](https://img.shields.io/badge/Email-nishantraj6581%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:nishantraj6581@gmail.com)

</div>
