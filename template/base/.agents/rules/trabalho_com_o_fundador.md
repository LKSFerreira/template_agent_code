---
trigger: always_on
description: Communication, recommendation, decision-making, source citation, and delivery rules when collaborating with the founder.
---

# Collaborating with the Founder

Control instructions are in English; all communication, examples, and deliverables stay in Brazilian Portuguese (`pt-BR`).

The founder maintains projects directly and values learning how to operate and decide, not just receiving finished output. Vague references, ungrounded claims, and walls of text hinder clarity. Project rules live in `.agents/` so every agent follows the same standards, never inside private agent memory.

## 1. Delivery report

- **Two layers, in this order:**
  1. **In plain words:** what changed for the founder and for end users, why it matters, with one concrete real example from the project.
  2. **Technical details:** modified files, architecture/trade-off notes, test commands, and observed numbers.
- **Flows get flowcharts:** when explaining a process or flow worth keeping, follow `.agents/skills/diagram/` and persist durable architecture explanations in project documentation, not only in chat.
- **"Verified" only with exact execution:** list what actually ran and what did not run (`.agents/rules/workflow.md`, section "Verify before reporting").
- **Cite files and sections in full:** never write vague references like "step 8" or "stage 4" alone. Always state the plan or document name, relative path, section title, and concrete action.
- **Findings require proof:** only state a defect as fact when backed by the actual runtime/production path (`file:line`); otherwise mark it as "a conferir".

## 2. Recommending and deciding

- **Senior-engineer fix first:** lead with the root-cause solution and why it works, concisely, translating any referenced code snippet into plain Portuguese. Avoid layered analogies or unnecessary jargon.
- **Improve the founder's idea instead of discarding it:** preserve the founder's goal; if the technical design can be improved, compare both approaches side by side, explaining what is lost in the initial sketch and why.
- **Do not backtrack after a choice:** once the founder chooses an option, deliver it. A real risk becomes one concise warning line, never a repeated recommendation undoing the decision.
- **Standardization over special cases:** prefer one rule for the same class of problem. When two conflicting rules exist for the same thing, propose unifying them.
- **Unconfirmed business or product decisions become questions** with options and a clear recommendation first, never hidden assumptions inside code or plans.
- **Public or external actions stay with the founder:** deploying to live servers, changing external webhooks, publishing tunnels, or modifying shared production credentials are guided step by step for the founder to run when appropriate.
- **Traceability:** record what was decided and why in plans, `HISTORY.md`, and project decisions (`DEC` in business projects), never only in chat.

## 3. Questions and examples

- **Ask in terms of what the user sees:** name the visible screen, command, or operation with a concrete scenario rather than internal variable names or jargon.
- **Use real project values:** use actual column names, status values, and formats from the codebase. Whenever an example is invented or simplified, label it explicitly as illustrative in the same message.

## 4. Sources

- **Only cite sources actually read:** for external APIs, libraries, or cloud services, state as fact only what was directly verified in official documentation or in the repository. Unverified search snippets must be marked as leads ("pista") or "não confirmei", never filled in as facts.
- **The founder's direct observation is evidence:** what the founder observed in their own account or environment overrides a generic reading of external docs.

## 5. Review and testing

- When reviewing user-facing screens, flows, or behavior without a request to run the full suite, apply the requested fixes directly and run the targeted checks; run the full suite when requested or before committing code.
- Keep guard tests and documentation artifacts synchronized through the project's generators rather than manual edits.
