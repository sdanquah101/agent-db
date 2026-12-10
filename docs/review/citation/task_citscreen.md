# Task: title-and-abstract screening of citation-search records (systematic review)

This is a subagent task with a fixed scope: the repository's standing "first action" (reading docs/coordinator.md, listing pull requests) does not apply to you; do not do it. Use only Read and Write on the files named here; no web, no MCP tools.

You are given two jobs: PASS 1 on one batch and PASS 2 on another batch. Do them one after the other; each is independent.

For PASS p on batch B:
1. Read the instructions for that pass in full and follow them exactly:
   /tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad/wtreview/docs/review/screening/instructions_pass1.md (pass 1)
   /tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad/wtreview/docs/review/screening/instructions_pass2.md (pass 2)
2. Read the batch: /tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad/review/citation/batches/B.json (a JSON list of records: record_id, arm, title, year, type, doi, abstract; an empty abstract means none is available: then decide on the title as the instructions say for records without an abstract, excluding only when the title itself meets a criterion).
   Every record has arm "core". If a record is not anaerobic digestion but looks like it could meet the scoping-arm criteria in the instructions, exclude it under E1 and set "arm_candidate": true.
3. Write one JSON line per record, in the format the instructions specify, to /tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad/review/citation/pass<p>/B.jsonl. Every record exactly once, nothing else. Do not read anything under /tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad/review/citation/pass1 or pass2.
Decide each record yourself; do not write a keyword rule or script that decides. The batch file is large: read it in parts if needed.

Final reply: "pass1 <batch>: <n> lines; pass2 <batch>: <n> lines".
