# B4 deck overlap review

Two new decks contain 50 cards: 25 Governance/ABAC and 25 Security/retention. `practice/check_b4_decks.py` compares normalized fronts against the existing 336 Databricks cards.

## Results

- Exact normalized front duplicates within the new decks or against prior Databricks decks: **0**.
- ID assignment remains based on the new deck ID and front; no legacy card was changed.
- The checker reported three lexical candidates at or above 0.62. Each is a related topic with a distinct decision:

| B4 card | Existing card | Decision |
|---|---|---|
| `External-location privilege boundary` | `dbx-unity-catalog`: `External location` | Keep both. The existing card defines credential + URI and basic grants; B4 tests that UC external-location privileges do not replace cloud IAM or table-level privileges. |
| `Choose a sharing mode from recipient identity` | `dbx-unity-catalog`: `Delta Sharing — provider và recipient` | Keep both. The existing card names provider/recipient objects and grants; B4 selects a trust mode based on recipient identity and credential/revocation risks. |
| `Column-mask return-type contract` | `dbx-b3-job-reliability`: `Upstream task output contract` | Keep both. One concerns type-compatible policy UDF results; the other concerns a task DAG's output contract. Shared “contract” wording is lexical noise. |

Three exact-front overlaps found in the first pass—workspace-catalog binding, storage credential, external location—were rewritten to advanced checks that add a distinct boundary/test. Recheck then returned zero exact fronts. The recheck JSON is `practice/runtime-evidence/b4-deck-review.json`.

This is an exact-front and focused lexical review, not proof that every card is semantically unique across all learning material. The two deck render/quiz surfaces have not been runtime tested; seed/deploy remain false.
