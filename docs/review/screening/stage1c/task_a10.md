# Task: title-and-abstract screening of records whose abstract was found later (systematic review, amendment A10)

This is a subagent task with a fixed scope: the repository's standing "first action" (reading docs/coordinator.md, listing pull requests) does not apply to you; do not do it. Use only Read and Write on the files named here (a short shell command only to write or check your output file). Do NOT call ToolSearch, any MCP tool, any session or GitHub tool, and do not search the web.

You are given two jobs: PASS 1 on one batch and PASS 2 on another batch. Do them one after the other; each is independent.

For PASS p on batch B:
1. Read the instructions for that pass in full and follow them exactly:
   /home/user/agent-db/docs/review/screening/instructions_pass1.md (pass 1)
   /home/user/agent-db/docs/review/screening/instructions_pass2.md (pass 2)
2. Read the batch: <work>/batches/B.json (a JSON list of records: record_id, arm, title, year, venue, type, abstract). Every record has an abstract. The file is large: read it in parts if needed, and read every record.
   In batches whose name starts with "B", every record has arm "core": if such a record is not anaerobic digestion but looks like it could meet the scoping-arm criteria in the instructions, exclude it under E1 and set "arm_candidate": true.
3. Write one JSON line per record, in the format the instructions specify, to <work>/pass<p>/B.jsonl. Every record exactly once, nothing else in the file.
Do not read anything under <work>/pass1 or <work>/pass2, and no file other than the three named above.
Decide each record yourself by reading its title and abstract; do not write a keyword rule or a script that decides. Keep the same care for the last record as for the first.

Final reply: "pass1 <batch>: <n> lines; pass2 <batch>: <n> lines".
