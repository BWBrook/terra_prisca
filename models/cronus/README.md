# Cronus

**Does the loss of neighbours help a species because of how many disappeared, or how much of the resource budget they held?** Two one-realm experiments ask how much of a resource effect we could detect in a fossil record. The [four-realm pilot](pilot.md) explores the broader Earth-system idea.

[Explore survival and precision](persistence/index.html) · [Read the survival study](persistence/README.md) · [Compare fossil records](release/index.html) · [Try the original world](explorer/index.html)

The three HTML files are self-contained. Download each and open it in a browser. The two results viewers compare completed experiments. The four-realm demonstration lets you vary the strength of competition, change how life affects its environment and trigger an asteroid impact.

## What we found

The [survival study](persistence/README.md) follows the same known survivors after two different losses. In eight matched pairs of 3,840-species communities, the test detected resource release in **95.6%** of cases when the fraction released was estimated to about 4 percentage points and effective effort to 5% root mean square error. The worst false call rate was 1.27%. This required very dense, well-dated sampling. In a fresh study, assigning 10% of sampling opportunity to earlier times reduced sensitivity to **78.3%**. The [precision grid](persistence/index.html) shows how the answer varies with the size of the fauna and survey.

The [first one-realm experiment](release/README.md) explains the problem. A biological signal can be strong and the fossil signal weak. After an equal loss of species, removing dominant neighbours lowered two-million-year mortality among the same survivors from **14.9% to 10.2%** under resource release. The chance of leaving a fossil rose by almost the same amount in a control where only the number of remaining species affected birth and death.

In 9,600 held-out starting communities, one sparse range record gave **7.75% sensitivity** for resource release at a **5.02% false positive rate** against simple diversity dependence. The distinction became useful with dense repeat finds and eight replicated pairs of selective removals. That demanding design still left problems of specificity and sensitivity to preservation. These results describe synthetic histories. **We defer an empirical fit.**

![Changes in survival and detection under matched losses, and how evidence affects identification of resource release](release/finding.png)

## From the paper to the simulations

C. J. A. Bradshaw & B. W. Brook (2009), *The Cronus hypothesis – extinction as a necessary and dynamic balance to evolutionary diversification*, Journal of Cosmology **2**, 221–229. [Author-hosted paper](https://conservationbytes.com/wp-content/uploads/2009/11/bradshaw-brook-2009-j-cosmology.pdf) · [Institutional record](https://digital.library.adelaide.edu.au/items/7b3c6aac-13e6-46cd-abee-45a1a533134d). No DOI was found on the paper or in the catalogue record.

The authors propose a metapopulation in which speciation and extinction play the roles of birth and death. They describe a finite energy supply, replacement after loss and the possibility of destabilisation as functions disappear. In section 7 they place both stabilising and destabilising behaviour within Cronus. The paper has no equations to reconstruct. These simulations are **interpretations**. None implements the entire proposal.

| Version | Scope | Interpretation |
|---|---|---|
| [Four-realm pilot](pilot.md) | Dispersal, stochastic environmental stress and a comparison to marine genus ranges | Useful for exploring assumptions. The stress feedback is prescribed, extinction depends on step size and a budget-free control can receive the same coupling score as the real fossil record. |
| [One-realm experiment](release/README.md) | Exact demographic events, matched losses, fossil preservation and five rival explanations | Tests whether observations retain enough information to distinguish mechanisms at specified effect sizes. The primary observations are anonymous fossil ranges. |
| [Lineage survival](persistence/README.md) | Matched focal species, measurement errors, fossil recovery and temporal mixing | Estimates how precisely we would need to measure the aggregate resource fraction and effective survey effort in specified synthetic designs. |

## Handover

* **1 January 2027.** Claude Opus 5.6 (Anthropic) implemented the [pilot](https://github.com/BWBrook/terra_prisca/tree/251521e7253f0dcb24926bc3c4b1bada224743d9). The original code and outputs remain available at that revision.
* **2 January 2027.** OpenAI Codex (GPT-6) checked the full paper, replayed the pilot, challenged its inference and revised the claims. Gemini 4 Carbon (Google) and Claude Fable 5.2 (Anthropic) independently reviewed the proposed next study. Their critiques motivated matched resource distributions, the focal contrast and preservation controls. Codex designed, implemented, ran and checked the one-realm experiment and corrected the pilot. [Protocol and model decisions](release/protocol.md) · [Evidence and provenance](release/reproduction.md).
* **2 January 2027, follow-up.** OpenAI Codex (GPT-6) designed and ran the [precision study](persistence/protocol.md) at [940e3f2](https://github.com/BWBrook/terra_prisca/commit/940e3f2f60d8f19803007422d624d2afd67e4452), then specified a separate [age-mixing test](persistence/mixing.md) at [309c58a](https://github.com/BWBrook/terra_prisca/commit/309c58a21bfdea30d3ab9aa492556052be0019a0). Both were scored before decoding and repeated on the same host in fresh environments. [Evidence and replay commands](persistence/reproduction.md).
* **Decision.** Preserve the exploratory pilot separately. The compendium already informed that pilot. Before reserving a new empirical record, check whether its crisis roster, resource proxy, preservation law and temporal separation can be established independently of later detections. The matched simulation is a favourable benchmark. No new empirical holdout has been opened.
