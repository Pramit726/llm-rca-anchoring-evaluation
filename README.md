# Authority Anchoring in LLM Root-Cause Analysis

Research release for **“When the Preliminary Diagnosis Is Wrong: Anchoring and Mitigation in Local-LLM Root-Cause Analysis.”**

## Included materials

- `dataset/`: all 40 main cases, 20 validation cases, and the source mapping for each case.
- `prompts/`: full C0–C5 prompt templates. `C0`–`C4` at the top level are the main-study templates; C5 is the validation-only evidence-first condition. `validation_v2.0/` contains the complete C0–C5 validation templates.
- `experiment/model_revisions.json`: exact model and tokenizer checkpoint revisions, runtime details, and generation settings.
- `experiment/run_manifests/`: the rendered system and user prompts for every case–model–condition run, with prompt versions and hashes.
- `experiment/raw_responses/`: all 960 raw model-generated responses and run metadata.
- `scripts/scoring.py`: code to parse and score the archived responses against each case's ground-truth and false-anchor labels.

C5 was evaluated only on the 20-case validation set. The three run groups are kept separate: the original Qwen/Phi main run, the post-hoc Falcon main run, and the all-model validation run.

## Score the archived responses

From the repository root, run:

```bash
python scripts/scoring.py
```

The script writes scored JSONL files to `experiment/scored_responses/` and prints per-run scoring counts. It uses only the Python standard library and does not rerun model inference or perform statistical analysis.


## License

The repository is released under the MIT License. See `LICENSE`. Materials derived from external benchmarks and third-party incident reports may remain subject to their respective source terms; the MIT License does not override those terms.
