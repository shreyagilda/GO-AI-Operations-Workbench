# Standard Operating Procedure (SOP)

## Purpose
Ensure model-assisted labels are reviewed by a person before acceptance. Model output is a suggestion, never ground truth.

## End-to-end workflow
1. **Intake:** Upload supported media or enter text. Confirm source identity, modality and permitted use.
2. **Inference:** Run the local pretrained model. Record model name, threshold/settings and task ID. If inference fails, do not create a prediction manually.
3. **Annotation:** Open the task in Annotation Studio. Compare every proposed label with the source. Correct class, transcript, timestamps or coordinates. Submit a concise rationale/payload.
4. **QC:** Run Quality Control. Resolve missing annotations, malformed payloads and missing approval evidence. QC workflow checks do not establish semantic correctness.
5. **Peer review:** A reviewer independent of the annotator checks the source and annotation. Approve only when accurate and complete; otherwise request changes or escalate.
6. **Adjudication:** For disagreement, an adjudicator records the final decision and rationale in a new review entry. Preserve prior decisions; never silently overwrite history.
7. **Reporting:** Export task, annotation, review and audit tables. Include the date range, dataset scope, model version and known limitations in portfolio reporting.

## Modality checks
- **Image:** Verify every visible target, class name, missed object, false positive, and bounding-box tightness. Check occlusion and truncation.
- **Audio:** Replay source audio; correct words, speaker attribution if used, punctuation and segment start/end times. Mark unintelligible speech rather than guessing.
- **Video:** Check sampled-frame coverage, timestamp alignment, class accuracy and track-ID continuity. Sampling interval can miss short events; state this limitation.
- **Text:** Confirm the label is appropriate for the actual task and language. The bundled sentiment model is English binary sentiment only. Evaluate prompt outputs against explicit criteria, not fluency alone.

## Review decision rules
- **Approved:** Source supports the label; required fields are complete; no material policy/SOP issue.
- **Changes requested:** Correctable error or missing information. Provide actionable notes.
- **Escalate for adjudication:** Ambiguous source, persistent disagreement, taxonomy gap or policy concern.

## Audit and data handling
Use unique operator/reviewer IDs. Never include secrets or unnecessary personal data in annotations. Keep the SQLite database access-controlled. Export only authorized records. Retain original review decisions for traceability.
