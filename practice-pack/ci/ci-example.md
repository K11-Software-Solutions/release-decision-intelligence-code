# A required check for Chapters 2 and 18

Run `python demo_gate.py` in this folder for ten synthetic examples using only Python 3.10 or later. To follow the Chapter 18 exercise, edit handoff.json and run `python demo_gate.py handoff.json`. The runner stamps the local fixture with a synthetic commit, run ID and current time. Copy expected.json together with the checker into your reviewed policy revision for the three-case example. These examples test the policy. They do not evaluate your application.

## Connect your evaluator

The evaluation job checks out the candidate, runs the team's actual tests and converts the results to a UTF-8 JSON object. In the following schema example the placeholders represent values read by that job. The SHA must be the commit the tests ran against. Use the workflow's default checkout and GITHUB_SHA consistently. Write the report as the last action of the assessment, including genuine failed and inconclusive cases. Preserve raw test results as separate evidence.

```json
{
  "schema": "rdi-example/1",
  "sha": "<tested commit>",
  "run": "<GITHUB_RUN_ID>",
  "attempt": "<GITHUB_RUN_ATTEMPT>",
  "finished_at": "<UTC ISO-8601 timestamp>",
  "cases": {"redaction": "pass", "handoff": "inconclusive", "answer-quality": "pass"}
}
```

Maintain the required case IDs in a reviewed manifest. For the example, expected.json contains:
```json
["redaction", "handoff", "answer-quality"]
```

An absent, duplicated, unknown or ungraded case holds the check. The example policy requires the finished report to be at most one hour old. The reviewed manifest and checker belong to the gate owner. In production, load both from a protected revision and only accept a report produced by the designated evaluator in this workflow attempt. The report fields alone do not authenticate its producer.

## GitHub Actions

The following is an integration excerpt for an existing workflow. It assumes your evaluation job has the ID `evaluate` and produces `evidence.json`. In that job, retain the report with this step:
```yaml
- name: Save evaluated cases
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: evidence-${{ github.run_attempt }}
    path: evidence.json
    if-no-files-found: error
```

Add the following entry under jobs. Replace the two policy repository placeholders with the repository you control and an approved full commit SHA containing check_evidence.py and expected.json. For a production deployment, use your organisation's approved action revisions.
```yaml
release_evidence:
  name: Release evidence
  needs: evaluate
  if: always()
  runs-on: ubuntu-latest
  permissions:
    contents: read
  steps:
    - name: Require a completed evaluator
      env:
        PRODUCER_RESULT: ${{ needs.evaluate.result }}
      run: test "$PRODUCER_RESULT" = success
    - uses: actions/checkout@v4
      with:
        repository: YOUR-ORG/YOUR-POLICY
        ref: YOUR-APPROVED-FULL-COMMIT-SHA
        path: policy
        persist-credentials: false
    - uses: actions/download-artifact@v4
      with:
        name: evidence-${{ github.run_attempt }}
        path: input
    - name: Apply release policy
      run: python policy/check_evidence.py input/evidence.json policy/expected.json
```
A successful evaluation job means the assessment ran to completion and its report was published. Its report can contain failing cases. Infrastructure failure, cancellation, or a skipped producer holds the gate. Use a uniquely named required check on the protected branch. Include both pull_request and merge_group workflow triggers when the repository uses a merge queue. A PR that changes the gate definition itself needs the gate owner's review.

https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
https://docs.github.com/en/actions/tutorials/store-and-share-data
