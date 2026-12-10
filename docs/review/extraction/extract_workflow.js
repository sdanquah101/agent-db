export const meta = {
  name: 'review-extraction',
  description: 'Data extraction and appraisal of included systematic-review studies: one pass fills the form, an independent pass checks every field against the full text',
  phases: [
    { title: 'Extract', detail: 'fill the form for each study from its full text' },
    { title: 'Check', detail: 'check every field against the full text and correct' },
  ],
}

const S = '/tmp/claude-0/-home-user-agent-db/42881527-dd81-58eb-b63a-1365c30a8f69/scratchpad'
const INSTR = S + '/wtreview/docs/review/extraction/instructions_extraction.md'
const B = S + '/review/extract/batches/'
const OUT = S + '/review/extract/'

const SUMMARY = {
  type: 'object',
  properties: { studies: { type: 'integer' }, written: { type: 'array', items: { type: 'string' } } },
  required: ['studies', 'written'],
}

const CONSENSUS = `Some studies have "text_file": "consensus" instead of a path. For those, read the paper through Consensus: load the tools with ToolSearch, query "select:mcp__Consensus__get_full_text"; call mcp__Consensus__get_full_text with dois=[the study's doi] (one paper per call); read up to three parts (follow a "Continue:" cursor alone), never one that says it may cost a credit. If it is not supplied, write the line with every field "not reported" and note "text not available".`

function prompt(batch, pass) {
  const common = `This is a subagent task with a fixed scope: the repository's standing "first action" (reading docs/coordinator.md, listing pull requests) does not apply to you; do not do it.

Read the instructions in full and follow them:
${INSTR}

Then read the batch (a JSON list; each study has record_id, arm, title, year, doi, venue, text_file):
${B}${batch}.json

For each study, read its full text (text_file). ${CONSENSUS}
The texts are long: read them in parts with offset and limit, and read every part you need (methods, data, results, discussion); do not decide from the abstract.`
  if (pass === 1) {
    return `You are the extracting pass in a systematic review. ${common}

Write one JSON line per study, in the batch's order, to:
${OUT}fill/${batch}.jsonl
(nothing else in the file). Do not read anything under ${OUT}check.

Return the number of studies and the record_ids you wrote.`
  }
  return `You are the checking pass in a systematic review: independent of the extracting pass, you check its work against the full text. ${common}

The extracting pass's lines are in:
${OUT}fill/${batch}.jsonl
Check every field of every line against the full text, as the instructions' "Checking pass" section says, and write the corrected lines (with "corrections") to:
${OUT}check/${batch}.jsonl
(one line per study, nothing else in the file).

Return the number of studies and the record_ids you wrote.`
}

const names = args.batches
log(`${names.length} batches`)
const results = await pipeline(
  names,
  (b) => agent(prompt(b, 1), { label: `${b} extract`, phase: 'Extract', schema: SUMMARY, agentType: 'general-purpose' }),
  (r1, b) => {
    if (!r1) return { batch: b, r1: null, r2: null }
    return agent(prompt(b, 2), { label: `${b} check`, phase: 'Check', schema: SUMMARY, agentType: 'general-purpose' })
      .then((r2) => ({ batch: b, r1, r2 }))
  },
)
const failed1 = names.filter((b, i) => !results[i] || !results[i].r1)
const failed2 = names.filter((b, i) => results[i] && results[i].r1 && !results[i].r2)
return { batches: names.length, failed_extract: failed1, failed_check: failed2 }
