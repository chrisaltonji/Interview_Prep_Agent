# GitHub Project #1: Interview Prep Agent CLI

**Purpose:** Public GitHub repo that demonstrates Anthropic API fluency for SA interviews.
**Format:** CLI tool (Python)
**Build time:** One focused evening with Claude Code.
**Interview hook:** "I built this to prep for talking to you."

---

## What It Does

User gives it a company name and a job posting. The agent researches the company, analyzes the role requirements, scores your resume against the posting, identifies gaps, and generates a targeted prep brief with talking points — all using Claude with tool calls visible in the terminal.

**Example session:**

```
$ interview-prep --resume resume.pdf --posting "https://boards.greenhouse.io/anthropic/jobs/..."

🎯 Interview Prep Agent
Loading resume... ✓
Fetching job posting... ✓

Analyzing role: Solutions Architect, Anthropic

[Tool Call] parse_job_posting → extracting requirements, tech stack, responsibilities...
[Tool Call] analyze_resume → mapping experience to role requirements...
[Tool Call] research_company → pulling recent news, product launches, company priorities...
[Tool Call] score_fit → calculating match across 6 dimensions...

═══════════════════════════════════════════════
PREP BRIEF: Solutions Architect — Anthropic
═══════════════════════════════════════════════

FIT SCORE: 74/100

STRONGEST MATCHES
  ✓ Customer-facing technical leadership (13 yrs)
  ✓ Production AI: shipped Anthropic API integration with
    prompt caching, tool use, streaming
  ✓ Enterprise adoption: scaled MBSE frameworks to 200 engineers
  ✓ Systems architecture: metamodel design, V&V frameworks

GAPS TO ADDRESS
  ⚠ No RAG/vector DB experience on resume (in progress)
  ⚠ No cloud AI platform credentials yet
  ⚠ Resume reads defense-heavy — lead with Divot story

RECENT COMPANY CONTEXT
  • Anthropic launched Claude 4.5 Sonnet in May 2026
  • Enterprise push: new SOC 2 compliance, expanded API features
  • Hiring heavily in Solutions — likely scaling customer deployments

SUGGESTED TALKING POINTS
  1. "I shipped a production app using your API — here's what I
     learned about prompt caching and cost optimization..."
  2. "My 13 years of customer-facing systems architecture maps
     directly to helping your customers design AI solutions..."
  3. "I enabled 200 engineers to adopt a new technical framework
     — that's the same adoption challenge your customers face..."

QUESTIONS TO ASK THEM
  1. "What does a typical customer engagement look like for an SA?"
  2. "How do you balance standardized solutions vs. custom work?"
  3. "What's the biggest challenge customers face post-deployment?"

You: What about the "you don't write code" question?

[Tool Call] analyze_resume → pulling AI development methodology...

For this role, frame it as: "I own architecture and verification.
I designed a multi-agent system with specialized subagents, built
production AI features with prompt caching and tool use, and
verify against automated test suites. Claude Code is my
implementation layer — the same way your customers will use Claude
as theirs. I'm a living demo of the product."
```

---

## Tools to Define (4 tools)

### 1. `parse_job_posting`
**Input:** job posting text (pasted or fetched from URL)
**Output:** structured extraction — title, requirements, tech stack, responsibilities, nice-to-haves, company, team
**Pattern demonstrated:** Structured output extraction from unstructured text

### 2. `analyze_resume`
**Input:** resume text + specific query (e.g., "find AI experience" or "map to these requirements")
**Output:** categorized experience mapped to the query
**Pattern demonstrated:** Targeted retrieval from a document, reusable across turns with different queries

### 3. `research_company`
**Input:** company name
**Output:** recent news, product launches, funding, hiring trends, strategic priorities
**Pattern demonstrated:** External data integration (web search or curated company data). Could use Claude's web search tool or a news API.

### 4. `score_fit`
**Input:** parsed job requirements + analyzed resume sections
**Output:** scored fit across dimensions (technical match, leadership, domain, AI depth, culture) with gap analysis
**Pattern demonstrated:** Tool chaining — this tool consumes outputs from tools 1 and 2. Shows Claude orchestrating a multi-step workflow.

---

## API Patterns Showcased

| Pattern | Where It Shows Up |
|---|---|
| **Tool use** | 4 tools with JSON schemas |
| **Parallel tool calls** | `parse_job_posting` + `analyze_resume` + `research_company` all fire on first message |
| **Sequential/chained calls** | Results from parse + analyze → fed into `score_fit` |
| **Streaming** | Response streams to terminal, tool calls shown as they execute |
| **Structured outputs** | Prep brief in consistent scored format |
| **Prompt caching** | System prompt (interviewing best practices, scoring rubric) cached across turns |
| **Multi-turn conversation** | User asks follow-ups: "What about the coding question?" / "Prep me for the system design round" |
| **Error handling** | If company research fails (private company, no news), Claude adapts and notes the gap |
| **Retry logic** | Exponential backoff on API rate limits |

---

## Repo Structure

```
interview-prep-agent/
├── README.md              ← Architecture doc (the star of the repo)
├── src/
│   ├── agent.py           ← Main agent loop (API calls, tool dispatch, streaming)
│   ├── tools.py           ← Tool definitions and implementations
│   ├── prompts.py         ← System prompt, scoring rubric, prompt caching config
│   └── models.py          ← Data models for postings, resume sections, scores
├── data/
│   ├── sample_resume.json ← Example resume data
│   └── sample_posting.json← Example job posting
├── tests/
│   └── test_tools.py      ← Tool unit tests
└── requirements.txt
```

---

## The README (This Is What Gets You Hired)

### 1. What It Does
3 sentences + demo GIF of a terminal session.

### 2. Architecture Diagram
```
User input (resume + posting)
        │
        ▼
   Agent Loop ──→ Anthropic API (Claude)
        │              │
        │         Tool Calls (parallel)
        │         ┌────┼────────┐
        │         ▼    ▼        ▼
        │     parse  analyze  research
        │     posting resume  company
        │         └────┼────────┘
        │              ▼
        │         score_fit (chained)
        │              │
        ▼              ▼
   Streamed Response ← Synthesized prep brief
```
Call out: prompt caching boundary, parallel vs. sequential calls, where errors are caught.

### 3. Design Decisions (ADR-style)
- **"Why 4 tools instead of one big prompt"** — Decomposed tools let Claude parallelize independent operations (parsing + research), reducing first-response latency. Each tool has a clear contract, making debugging and testing straightforward. Discuss when you'd consolidate (simpler use case, latency not a concern).
- **"Why prompt caching"** — System prompt with scoring rubric and interview best practices is ~2K tokens, stable across turns. Caching cuts input costs ~50% for multi-turn conversations. Call out the cache_control ephemeral block.
- **"Why parallel then sequential"** — Parsing, resume analysis, and company research are independent. Fit scoring depends on the first three. Claude naturally handles this — it calls independent tools in parallel, waits for results, then calls the dependent tool. No orchestration code needed.
- **"Error handling philosophy"** — Tools return structured error objects, not exceptions. Claude sees the error and adapts its response ("I couldn't find recent news for this company, so I'll focus on the role requirements"). Graceful degradation, not crashes.

### 4. What I'd Change at Scale
- "For a job search platform, I'd add a RAG layer over a database of company profiles and posting history instead of live web search per request"
- "For multi-user, I'd add per-user resume caching and rate limiting through a proxy layer"
- "For production, I'd add Langfuse for cost-per-prep-brief and latency tracking, and an eval harness measuring prep quality against interview outcomes"
- "For enterprise (a recruiting firm), I'd add role-specific scoring rubrics as configurable prompts, not hardcoded"

### 5. Run It
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key
python -m src.agent --resume data/sample_resume.json --posting data/sample_posting.json
```

---

## What This Proves in an Interview

1. **Anthropic API fluency** — tool use, streaming, prompt caching, structured outputs, error handling, all used correctly in a real application
2. **SA-level thinking** — README explains architecture decisions with tradeoffs, not just implementation. "What I'd change at scale" maps directly to customer conversations.
3. **Practical builder** — this is a useful tool, not a toy. You actually use it. "I built this to prep for talking to you" is unforgettable.
4. **Multi-step reasoning** — the agent orchestrates parallel and sequential tool calls to produce a synthesized output. This is the pattern behind every enterprise AI deployment.
5. **Production awareness** — error handling, retry logic, cost optimization, observability hooks. You think about what happens after the demo.

---

## Build Plan

1. Claude Code scaffolds repo structure
2. You design the 4 tool schemas (this is your architecture work — what inputs, what outputs, what contract)
3. Claude Code implements tools, agent loop, streaming, prompt caching
4. You review every file with the SA workflow prompt active
5. Test with your actual resume and a real job posting
6. Write the README (architect it, Claude drafts, you edit for voice)
7. Push to GitHub

One evening. Two if you want to polish the README.
