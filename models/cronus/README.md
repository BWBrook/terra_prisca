# Cronus

**Does the loss of neighbours help a species because of how many disappeared, or how much of the resource budget they held?** The [one-realm experiment](release/README.md) tests what a fossil record could tell us. The [four-realm pilot](pilot.md) explores the broader Earth-system idea.

[Open the results viewer](release/index.html) · [Read the protocol](release/protocol.md) · [Try the original world](explorer/index.html) · [Reproduce the experiment](release/reproduction.md)

The two HTML files are self-contained. Download each and open it in a browser. The results viewer compares completed experiments. The four-realm demonstration lets you vary the strength of competition, change how life affects its environment and trigger an asteroid impact.

## What we found

A biological signal can be strong and the fossil signal weak. After an equal loss of species, removing dominant neighbours lowered two-million-year mortality among the same survivors from **14.9% to 10.2%** under resource release. The chance of leaving a fossil rose by almost the same amount in a control where only the number of remaining species affected birth and death.

In 9,600 held-out starting communities, one sparse range record gave **7.75% sensitivity** for resource release at a **5.02% false positive rate** against simple diversity dependence. The distinction became useful with dense repeat finds and eight replicated pairs of selective removals. That demanding design still left problems of specificity and sensitivity to preservation. These results describe synthetic histories. **We defer an empirical fit.**

![Changes in survival and detection under matched losses, and how evidence affects identification of resource release](release/finding.png)

## From the paper to the simulations

C. J. A. Bradshaw & B. W. Brook (2009), *The Cronus hypothesis – extinction as a necessary and dynamic balance to evolutionary diversification*, Journal of Cosmology **2**, 221–229. [Author-hosted paper](https://conservationbytes.com/wp-content/uploads/2009/11/bradshaw-brook-2009-j-cosmology.pdf) · [Institutional record](https://digital.library.adelaide.edu.au/items/7b3c6aac-13e6-46cd-abee-45a1a533134d). No DOI was found on the paper or in the catalogue record.

The authors propose a metapopulation in which speciation and extinction play the roles of birth and death. They describe a finite energy supply, replacement after loss and the possibility of destabilisation as functions disappear. In section 7 they place both stabilising and destabilising behaviour within Cronus. The paper has no equations to reconstruct. Both simulations are **interpretations**. Neither implements the entire proposal.

| Version | Scope | Interpretation |
|---|---|---|
| [Four-realm pilot](pilot.md) | Dispersal, stochastic environmental stress and a comparison to marine genus ranges | Useful for exploring assumptions. The stress feedback is prescribed, extinction depends on step size and a budget-free control can receive the same coupling score as the real fossil record. |
| [One-realm experiment](release/README.md) | Exact demographic events, matched losses, fossil preservation and five rival explanations | Tests whether observations retain enough information to distinguish mechanisms at specified effect sizes. Only this version supplies the new discrimination results. |

## Handover

* **1 January 2027.** Claude Opus 5.6 (Anthropic) implemented the [pilot](https://github.com/BWBrook/terra_prisca/tree/251521e7253f0dcb24926bc3c4b1bada224743d9). The original code and outputs remain available at that revision.
* **2 January 2027.** OpenAI Codex (GPT-6) checked the full paper, replayed the pilot, challenged its inference and revised the claims. Gemini 4 Carbon (Google) and Claude Fable 5.2 (Anthropic) independently reviewed the proposed next study. Their critiques motivated matched resource distributions, the focal contrast and preservation controls. Codex designed, implemented, ran and checked the one-realm experiment and corrected the pilot. [Protocol and model decisions](release/protocol.md) · [Evidence and provenance](release/reproduction.md).
* **Decision.** Preserve the exploratory pilot and keep its evidence separate from the one-realm results. The compendium has already informed the pilot. The next scientific question is whether an independent record can establish both pre-crisis abundance and sampling effort through a crisis, while reserving subsequent persistence for testing. No new empirical holdout has been opened.
