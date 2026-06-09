"""
data/seed_questions.py

Hand-written reference questions — one per domain topic.
These serve two purposes:
  1. Few-shot examples injected into the QuestionGen subagent prompt
  2. Initial question bank so the app is usable before generation runs

These are based on the official CCA-F exam guide sample questions and style.
Each must be scenario-based (no definition questions).
"""

from data.models import Question

SEED_QUESTIONS: list[Question] = [

    # ─── DOMAIN 1: Agentic Architecture ───────────────────────────────────────

    Question(
        id="seed-d1-001",
        domain=1,
        topic="failure_handling_and_recovery",
        difficulty="medium",
        source="seed",
        scenario_text=(
            "An orchestrator agent spawns four subagents in parallel to process different "
            "sections of a large document. One subagent encounters a permission error on a "
            "file system tool and halts. The other three complete successfully and return results."
        ),
        choice_a="Immediately terminate all remaining subagents and return a top-level error to the user.",
        choice_b="Ignore the failed subagent and silently return results from the three successful ones.",
        choice_c="Surface the partial failure to the user, return results from successful subagents, and request clarification before retrying.",
        choice_d="Automatically retry the failed subagent with elevated permissions to resolve the error autonomously.",
        correct_choice="C",
        explanation=(
            "Minimal-footprint and human-in-the-loop principles require that permission errors "
            "be surfaced to the user rather than resolved autonomously. The orchestrator should "
            "return what it has, be transparent about the failure, and let the user decide whether "
            "to retry or abandon."
        ),
        distractor_a="Terminating all subagents is unnecessarily destructive when three-quarters of the task succeeded — partial results have value.",
        distractor_b="Silently returning incomplete results is deceptive and violates the transparency requirement of minimal-footprint design.",
        distractor_c=None,  # C is correct
        distractor_d="Autonomously escalating permissions violates the minimal-footprint principle — the agent must not acquire capabilities it was not explicitly granted.",
    ),

    Question(
        id="seed-d1-002",
        domain=1,
        topic="sequential_vs_parallel_execution",
        difficulty="medium",
        source="seed",
        scenario_text=(
            "A research agent must: (1) fetch a company's latest earnings report, "
            "(2) fetch the industry benchmark data, and (3) write a comparative analysis "
            "using both documents. A developer is deciding whether steps 1 and 2 should "
            "run sequentially or in parallel."
        ),
        choice_a="Run steps 1 and 2 sequentially because parallel execution increases the risk of tool errors.",
        choice_b="Run steps 1 and 2 in parallel because they have no dependency on each other and parallelism reduces total latency.",
        choice_c="Run step 1 first, then pass its output to step 2 so that step 2 can use contextual information from step 1.",
        choice_d="Skip steps 1 and 2 and have Claude generate the analysis from its training data to avoid external tool calls.",
        correct_choice="B",
        explanation=(
            "Steps 1 and 2 are independent — neither requires the output of the other. "
            "Running them in parallel is the correct architectural choice because it halves "
            "the fetch latency with no correctness tradeoff. Step 3 correctly waits for both "
            "results before executing."
        ),
        distractor_a="Parallel execution does not inherently increase error risk — each tool call is independent and error handling applies equally to both patterns.",
        distractor_b=None,  # B is correct
        distractor_c="There is no contextual dependency between the earnings report and the industry benchmark — this justification is fabricated.",
        distractor_d="Using training data instead of fetching current documents would produce stale, potentially incorrect analysis — tool use exists precisely for this case.",
    ),

    # ─── DOMAIN 2: Claude Code Configuration ──────────────────────────────────

    Question(
        id="seed-d2-001",
        domain=2,
        topic="settings_json_vs_local",
        difficulty="medium",
        source="seed",
        scenario_text=(
            "A developer wants Claude Code to run `npm test` and `npm run build` without "
            "confirmation prompts, while still requiring approval for all other Bash commands. "
            "This allowlist should apply to every developer who clones the repository."
        ),
        choice_a="In the user's global `~/.claude/settings.json` under `allowedTools`.",
        choice_b="In the project's `.claude/settings.json` under `allowedTools`, committed to version control.",
        choice_c="In the project's `CLAUDE.md` as a natural-language permission instruction.",
        choice_d="In the project's `.claude/settings.local.json` under `allowedTools`.",
        correct_choice="B",
        explanation=(
            "Project-level `.claude/settings.json` committed to version control is the correct "
            "location for tool permissions that should apply consistently to all project contributors. "
            "This is the canonical way to share enforced tool permissions across a team."
        ),
        distractor_a="Global settings apply to every project on that machine, not just this one — they cannot be scoped to a repository.",
        distractor_b=None,  # B is correct
        distractor_c="CLAUDE.md instructions are behavioural guidance, not enforced tool permissions — Claude may choose to follow them but they are not hard constraints.",
        distractor_d="`settings.local.json` is for personal, machine-specific overrides that must not be committed — it would not apply to other developers who clone the repo.",
    ),

    # ─── DOMAIN 3: Prompt Engineering ─────────────────────────────────────────

    Question(
        id="seed-d3-001",
        domain=3,
        topic="PRECISE_framework",
        difficulty="medium",
        source="seed",
        scenario_text=(
            "A production customer-support system prompt follows the PRECISE framework with "
            "a clear Persona, detailed Instructions, and rich Context. Despite this, Claude's "
            "responses vary noticeably in tone and length across sessions. A review of the "
            "prompt reveals there is no Examples section."
        ),
        choice_a="The Persona definition is too broad and needs to be narrowed with more specific attributes.",
        choice_b="Without concrete Examples, Claude lacks a calibration anchor for tone, length, and format.",
        choice_c="The Instructions section is too long and is causing the model to selectively ignore guidance.",
        choice_d="The Context section is conflicting with the Persona and should be shortened.",
        correct_choice="B",
        explanation=(
            "The Examples component of PRECISE functions as a behavioural anchor — it shows "
            "Claude precisely what a correct response looks like in terms of length, tone, and "
            "structure. Without it, Claude interpolates from pre-training, producing variance. "
            "Adding two or three worked examples of ideal responses is the fastest fix."
        ),
        distractor_a="A broad Persona contributes to inconsistency but the scenario specifically states the prompt was reviewed and the Examples section is missing — this is the root cause.",
        distractor_b=None,  # B is correct
        distractor_c="Instruction length can cause issues but the scenario provides no evidence of instruction overload — the missing Examples section is the explicit gap.",
        distractor_d="There is no stated evidence of a Persona/Context conflict — this is speculation unsupported by the scenario.",
    ),

    # ─── DOMAIN 4: Tool Design & MCP ──────────────────────────────────────────

    Question(
        id="seed-d4-001",
        domain=4,
        topic="stdio_vs_sse_transport",
        difficulty="hard",
        source="seed",
        scenario_text=(
            "You are building an MCP server that needs to stream large file contents to Claude "
            "in real time during a long-running analysis task. The server will run on a remote "
            "host, not locally on the same machine as the Claude Code client."
        ),
        choice_a="Use stdio transport because it has lower latency than SSE for large payloads.",
        choice_b="Use SSE transport because the server is remote and stdio requires the process to run locally.",
        choice_c="Use stdio transport and SSH tunnel the connection to simulate local execution.",
        choice_d="Use SSE transport only if the file size exceeds 10MB; otherwise use stdio.",
        correct_choice="B",
        explanation=(
            "stdio transport requires the MCP server process to run locally and communicate "
            "via standard input/output. For a remote server, SSE (Server-Sent Events) over HTTP "
            "is the correct transport choice — it is designed for network-accessible MCP servers "
            "and supports streaming responses natively."
        ),
        distractor_a="stdio does not have lower latency for large payloads — it requires local process execution and cannot reach a remote host directly.",
        distractor_b=None,  # B is correct
        distractor_c="SSH tunneling to simulate local execution adds operational complexity and is not the intended architectural pattern — SSE exists precisely for remote servers.",
        distractor_d="Transport choice is determined by server location (local vs. remote), not file size — there is no 10MB threshold in the MCP specification.",
    ),

    # ─── DOMAIN 5: Context Management ─────────────────────────────────────────

    Question(
        id="seed-d5-001",
        domain=5,
        topic="prompt_caching",
        difficulty="medium",
        source="seed",
        scenario_text=(
            "A developer is building a legal document analysis system. Each API call sends "
            "a 50,000-token system prompt containing the full legal rulebook, followed by "
            "a short user question about a specific clause. The system processes approximately "
            "500 queries per day against the same rulebook."
        ),
        choice_a="Reduce the system prompt to under 1,024 tokens to avoid hitting context window limits.",
        choice_b="Place a `cache_control` breakpoint at the end of the static rulebook content so it is cached across requests.",
        choice_c="Switch to a smaller model that handles large prompts more efficiently.",
        choice_d="Summarize the rulebook into 5,000 tokens before each request to reduce costs.",
        correct_choice="B",
        explanation=(
            "The rulebook is static across all 500 daily queries — it is the ideal candidate "
            "for prompt caching. Placing a `cache_control` breakpoint at the end of the rulebook "
            "allows Anthropic's infrastructure to cache the KV computation, dramatically reducing "
            "both latency and cost for subsequent requests that hit the same cache prefix."
        ),
        distractor_a="Reducing the system prompt defeats the purpose — the full rulebook is required for accurate answers. The solution is to cache it, not truncate it.",
        distractor_b=None,  # B is correct
        distractor_c="Switching models does not address the underlying inefficiency — the same 50,000 tokens would be processed on every request regardless of model size.",
        distractor_d="Summarizing the rulebook introduces information loss and adds latency for every request — caching preserves full fidelity at lower cost.",
    ),
]
