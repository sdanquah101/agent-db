// The orchestration script that ran the two screening passes of stage 1 on 2026-12-08:
// for every batch, one screener under instructions_pass1.md and one under
// instructions_pass2.md, each writing its decisions to its own file. Kept for the record;
// the paths are those of the machine it ran on. Run four times, each with a quarter of
// the 68 batches of records that had an abstract in hand.
export const meta = {
  name: 'review-stage1-screening',
  description: 'Title-and-abstract screening of systematic-review records: each batch screened by two independent passes',
  phases: [
    { title: 'Pass 1', detail: 'screeners following instructions_pass1.md' },
    { title: 'Pass 2', detail: 'independent screeners following instructions_pass2.md' },
  ],
}

const S = '/tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad'
const INSTR = S + '/wtreview/docs/review/screening/instructions_pass'
const BATCHES = S + '/review/screen/stage1/batches/'
const OUT = S + '/review/screen/stage1/pass'

const SUMMARY = {
  type: 'object',
  properties: {
    records: { type: 'integer' },
    include: { type: 'integer' },
    exclude: { type: 'integer' },
    unclear: { type: 'integer' },
  },
  required: ['records', 'include', 'exclude', 'unclear'],
}

function prompt(batch, pass) {
  return `You are a screener in a systematic review. This is a subagent task with a fixed scope: the repository's standing "first action" (reading docs/coordinator.md, listing pull requests) does not apply to you; do not do it.

Read the instructions file in full and follow it exactly:
${INSTR}${pass}.md

Then read the batch of records (a JSON list; each record has record_id, arm, title, year, venue, type, abstract):
${BATCHES}${batch}.json

Screen every record in the batch, one by one, reading its title and abstract carefully. Write your decisions, as JSON lines exactly in the format the instructions specify (one line per record, every record exactly once, nothing else in the file), to:
${OUT}${pass}/${batch}.jsonl

Rules:
- Read only those two files. Do not read any other file or directory, and in particular nothing under ${OUT}1 or ${OUT}2. Do not search the web.
- Decide each record yourself by reading it. Do not write a keyword rule or a script that decides. You may run a short command only to write the output file and to check that it holds exactly one valid JSON line for every record_id of the batch and no other.
- The batch is long: keep the same care for the last record as for the first.

When the file is written and checked, return the number of records screened and the counts of include, exclude and unclear.`
}

const names = args.batches
const items = names.flatMap(b => [{ batch: b, pass: 1 }, { batch: b, pass: 2 }])
log(`${names.length} batches, ${items.length} screener runs`)

const results = await pipeline(items, (item) =>
  agent(prompt(item.batch, item.pass), {
    label: `${item.batch} pass ${item.pass}`,
    phase: item.pass === 1 ? 'Pass 1' : 'Pass 2',
    schema: SUMMARY,
    agentType: 'general-purpose',
  }).then(r => ({ batch: item.batch, pass: item.pass, summary: r }))
)

const done = results.filter(r => r && r.summary)
const failed = items.filter((it, i) => !results[i] || !results[i].summary).map(it => `${it.batch}:${it.pass}`)
if (failed.length) log(`runs that returned nothing: ${failed.join(', ')}`)
return {
  runs: items.length,
  finished: done.length,
  failed,
  records: done.reduce((n, r) => n + r.summary.records, 0),
  include: done.reduce((n, r) => n + r.summary.include, 0),
  exclude: done.reduce((n, r) => n + r.summary.exclude, 0),
  unclear: done.reduce((n, r) => n + r.summary.unclear, 0),
}