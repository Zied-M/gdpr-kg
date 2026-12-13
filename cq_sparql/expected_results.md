# Expected results

Every count below was written before the query was run against the article it tests, and
the runners compare their output with it. A count is a fixture: a mismatch is investigated
as a defect in the data or the model, not resolved by editing the expectation.

Regime: `M` = OWL 2 RL materialised graph, `P` = plain graph.

## Article 6 (TBox + Articles 6, 13)

Runner: `run_owlrl_art6.py`

| Query | Checks | Regime | Expected rows |
|---|---|---|---|
| `CQ-B1_lawful_bases.rq` | lawful bases | M | 6 |
| `CQ-B2_basis_conditions.rq` | per-basis conditions | M | 3 |
| `CQ-B3_basis_in_union_or_ms_law.rq` | bases requiring Union/MS law | M | 2 |
| `CQ-B4_li_public_authority_exclusion.rq` | LI public-authority exclusion | M | 1 |
| `CQ-C5x_cross_article_basis.rq` | cross-article (basis touched across articles) | M | 2 |

## Article 12 (TBox + Articles 6, 12, 13)

Runner: `run_owlrl_art12.py`

| Query | Checks | Regime | Expected rows |
|---|---|---|---|
| `CQ-C1_article_to_norms_grounded.rq` | article -> grounded norms | M | 61 |
| `CQ-C2_uniform_grounding.rq` | uniform grounding (0 = pass) | M | 0 |
| `CQ-C3_bearer.rq` | obligation -> bearer | M | 34 |
| `CQ-C4_referenced_actor.rq` | obligation -> referenced actor | P | 4 |
| `CQ-C5_domain_concept.rq` | obligation -> disclosed concept | P | 5 |
| `CQ-C5x_cross_article_basis.rq` | cross-article basis (Point-join) | M | 2 |
| `CQ-C7_temporal.rq` | temporal triggers | M | 21 |
| `CQ-C6_provenance_review.rq` | provenance and review status: direct / inherited / total | M | 46 / 89 / 135 |

Structural checks run by the same runner:

| Check | Expected |
|---|---|
| gdprkg:hasTimeLimit edges | 5 |
| gdprkg:grantsPermissionTo edges | 6 |
| gdprkg:grantsPermissionTo objects all = ex:actor-controller | True |
| gdprkg:referencesProvision edges on Art-12 subjects | 49 |
| ex: Permission instances | 6 |
| ex: Permission instances inferring all 4 types {Permission,PrimaryNormativeUnit,NormativeElement,GroundedConcept} | 6 |
| owl:Nothing members | 0 |
| dangling ex: object IRIs (never a subject across the closed graph) | 0 |

## Article 14 (TBox + Articles 6, 12, 13, 14)

Runner: `run_owlrl_art14.py`

| Query | Checks | Regime | Expected rows |
|---|---|---|---|
| `CQ-C1_article_to_norms_grounded.rq` | article -> grounded norms | M | 102 |
| `CQ-C2_uniform_grounding.rq` | uniform grounding (0 = pass) | M | 0 |
| `CQ-C3_bearer.rq` | obligation -> bearer | M | 58 |
| `CQ-C4_referenced_actor.rq` | obligation -> referenced actor | P | 9 |
| `CQ-C5_domain_concept.rq` | obligation -> disclosed concept | P | 11 |
| `CQ-C5x_cross_article_basis.rq` | cross-article basis (Point-join) | M | 4 |
| `CQ-C7_temporal.rq` | temporal triggers (frozen label filter) | M | 44 |
| `CQ-A1_art13_coverage.rq` | obligations + grounding (unscoped) | M | 58 |
| `CQ-A3_conditional_duties.rq` | conditional duties (Art 13/14) | M | 111 |
| `CQ-A4_art13_exemption.rq` | exemptions, grouped (unscoped) | M | 8 |
| `CQ-A5_art14_exemptions.rq` | Art-14 exemptions -> defeated duties | M | 92 |
| `CQ-A6_art14_remaining_obligation.rq` | duty surviving the 14(5)(b) exemption | M | 1 |
| `CQ-A8_art14_timing.rq` | Art-14 timing (fixed + event) | M | 66 |
| `CQ-B1_lawful_bases.rq` | lawful bases (REGRESSION) | M | 6 |
| `CQ-B2_basis_conditions.rq` | basis -> condition (REGRESSION) | M | 3 |
| `CQ-B3_basis_in_union_or_ms_law.rq` | bases needing Union/MS law (REGRESSION) | M | 2 |
| `CQ-B4_li_public_authority_exclusion.rq` | LI public-authority carve-out (REGRESSION) | M | 1 |
| `CQ-C6_provenance_review.rq` | provenance and review status: direct / inherited / total | M | 70 / 258 / 328 |

Structural checks run by the same runner:

| Check | Expected |
|---|---|
| Art-14 Obligation instances | 24 |
| Art-14 Condition instances | 12 |
| Art-14 Exception instances | 4 |
| gdprkg:hasTimeLimit edges on Art-14 subjects | 22 |
| gdprkg:hasTimeLimit edges, COMBINED (5 art12 + 22 art14) | 27 |
| gdprkg:hasTimeLimit distinct strings on Art-14 subjects (one shared 14(3)(a) string) | 1 |
| gdprkg:appliesIf edges on Art-14 subjects | 54 |
| gdprkg:hasException edges on Art-14 subjects (23 obligations x 4 grounds) | 92 |
| gdprkg:disclosedToDataSubject on Art-14 subjects | 23 |
| gdprkg:disclosedToDataSubject COMBINED (21 art13 + 23 art14) | 44 |
| gdprkg:disclosedToDataSubject objects all = ex:actor-data-subject | True |
| gdprkg:disclosesConcept on Art-14 subjects | 6 |
| gdprkg:disclosesConcept COMBINED (5 art13 + 6 art14) | 11 |
| gdprkg:referencesActor on Art-14 subjects | 5 |
| gdprkg:referencesActor COMBINED (3 art13 + 1 art12 + 5 art14) | 9 |
| gdprkg:referencesProvision CITATIONS on Art-14 subjects UNCHANGED at 11 | 11 |
| gdprkg:referencesProvision scope edges on Art-14 subjects | 16 |
| gdprkg:referencesProvision on Art-14 subjects, TOTAL | 27 |
| gdprkg:referencesProvision on Art-12 subjects (UNCHANGED by the rewire) | 49 |
| gdprkg:reliesOnLegalBasis COMBINED (2 art13 + 2 art14) | 4 |
| gdprkg:reliesOnLegalBasis on Art-14 subjects | 2 |
| forbidden gdprkg:hasLegalEffect on Art-14 nodes (unchanged, still 0) | 0 |
| gdprkg:notApplicableIf on Art-14 nodes (the 23 collection-source edges) | 23 |
| all 23 are gdprkg:Obligation subjects | True |
| all 23 target the ONE shared node ex:cond-collected-from-data-subject | True |
| notApplicableIf on a gdprkg:LegalBasis - MUST be 0 | 0 |
| ex:obl-art14-5-b-protective-measures is NOT among them (outside the 14(1)-(4) scope) | True |
| gdprkg:grantsPermissionTo edges (REGRESSION, art12) | 6 |
| ex: gdprkg:Permission instances (REGRESSION, art12) | 6 |
| Art-14 gdprkg:Permission instances (Art 14 grants no discretionary power) | 0 |
| ex:ref-art89 typed gdprkg:ReferencedProvision (the ONE new stub) | True |
| ex:ref-art89 in-edges (referencesProvision from exc-art14-5-b) | 1 |
| ex:concept-data-category typed gdprkg:DataCategory (canonical node) | True |
| ex:concept-data-category INFERS gdprkg:DisclosableConcept (range of disclosesConcept) | True |
| ex:concept-data-category is NOT a GroundedConcept | False |
| ex:actor-personal-data-source typed gdprkg:Actor_PersonalDataSource | True |
| ex:actor-personal-data-source INFERS gdprkg:Actor (range of referencesActor) | True |
| canonical concept-/actor-/ref- nodes carrying an article suffix (must be 0) | 0 |
| ex:concept-* canonical nodes (6 reused-from-art13 + 1 minted) | 7 |
| ex:actor-* canonical nodes (5 reused-from-art13 + 1 minted) | 6 |
| ex:ref-art14 occurrences anywhere in the 5-file union (REWIRED AWAY -> 0) | 0 |
| ex:art14 referencesProvision in-edges from art12.ttl (obl-12-1-form, obl-12-5-free, perm-12-7-icons) | 3 |
| owl:Nothing members | 0 |
| dangling ex: object IRIs (never a subject across the closed graph) | 0 |

## Article 46 (TBox + all five articles)

Runner: `run_owlrl_art46.py`

| Query | Checks | Regime | Expected rows |
|---|---|---|---|
| `CQ-C1_article_to_norms_grounded.rq` | article -> grounded norms | M | 107 |
| `CQ-C2_uniform_grounding.rq` | uniform grounding (0 = pass) | M | 0 |
| `CQ-C3_bearer.rq` | obligation -> bearer | M | 59 |
| `CQ-C4_referenced_actor.rq` | obligation -> referenced actor | P | 9 |
| `CQ-C5_domain_concept.rq` | obligation -> disclosed concept | P | 11 |
| `CQ-C5x_cross_article_basis.rq` | cross-article basis (Point-join) | M | 4 |
| `CQ-C7_temporal.rq` | temporal triggers (frozen label filter) | M | 44 |
| `CQ-A1_art13_coverage.rq` | obligations + grounding (unscoped) | M | 59 |
| `CQ-A3_conditional_duties.rq` | conditional duties | M | 112 |
| `CQ-A4_art13_exemption.rq` | exemptions, grouped (unscoped) | M | 8 |
| `CQ-A5_art14_exemptions.rq` | Art-14 exemptions -> defeated duties (REGRESSION) | M | 92 |
| `CQ-A6_art14_remaining_obligation.rq` | duty surviving 14(5)(b) (REGRESSION) | M | 1 |
| `CQ-A8_art14_timing.rq` | Art-14 timing (REGRESSION) | M | 66 |
| `CQ-B1_lawful_bases.rq` | lawful bases (REGRESSION) | M | 6 |
| `CQ-B2_basis_conditions.rq` | basis -> condition (REGRESSION) | M | 3 |
| `CQ-B3_basis_in_union_or_ms_law.rq` | bases needing Union/MS law (REGRESSION) | M | 2 |
| `CQ-B4_li_public_authority_exclusion.rq` | LI public-authority carve-out (REGRESSION) | M | 1 |
| `CQ-C6_provenance_review.rq` | provenance and review status: direct / inherited / total | M | 80 / 262 / 342 |

Structural checks run by the same runner:

| Check | Expected |
|---|---|
| Art-46 Obligation instances | 1 |
| Art-46 Permission instances | 1 |
| Art-46 TransferMechanism instances | 8 |
| Art-46 Condition instances | 4 |
| Art-46 Exception instances | 0 |
| Art-46 mechanisms grounded in 8 DISTINCT points | 8 |
| Art-46 mechanism grounding points are exactly 46(2)(a)-(f) + 46(3)(a)-(b) | True |
| gdprkg:providesSafeguard edges | 8 |
| gdprkg:providesSafeguard objects ALL = ex:concept-safeguard (canonical shared node) | True |
| every TransferMechanism infers gdprkg:GroundedConcept | True |
| NO TransferMechanism infers gdprkg:PrimaryNormativeUnit | False |
| NO TransferMechanism infers gdprkg:NormativeElement (seeAlso, not referencesProvision) | False |
| gdprkg:notApplicableIf edges, WHOLE UNION (1 art46 + 23 art14) | 24 |
| Art-46 notApplicableIf edges on ex:perm-46-1-transfer | 1 |
| that edge's object is ex:cond-46-1-adequacy-decision-exists | True |
| Collection-source notApplicableIf edges, all subjects are art14 Obligations | True |
| Collection-source notApplicableIf edges all target ex:cond-collected-from-data-subject | True |
| notApplicableIf on a gdprkg:LegalBasis - MUST be 0 | 0 |
| the 46(1) Permission infers NormativeElement | True |
| gdprkg:grantsPermissionTo on Art-46 subjects | 2 |
| Art-46 permission bearers = {controller, processor} | True |
| gdprkg:grantsPermissionTo COMBINED (6 art12 + 2 art46) | 8 |
| gdprkg:Permission instances COMBINED | 7 |
| imposesObligationOn -> ex:actor-supervisory-authority | 1 |
| imposesObligationOn -> ex:actor-controller UNCHANGED at 58 | 58 |
| gdprkg:appliesIf on Art-46 subjects (2 on the Permission + 1 on the Obligation) | 3 |
| gdprkg:referencesProvision on Art-46 subjects (the other 5 use seeAlso) | 2 |
| rdfs:seeAlso from Art-46 mechanisms to stubs | 5 |
| gdprkg:LegalEffect instances, WHOLE UNION | 0 |
| gdprkg:LegalBasis instances, WHOLE UNION (unchanged at 6; a 7th = the forbidden typing) | 6 |
| ReferencedProvision individuals COMBINED (17 - 1 rewired away + 5 new) | 21 |
| ex:ref-art47 REUSED, declared exactly ONCE across the union (zero duplicate stubs) | 1 |
| ex:actor-processor typed gdprkg:Processor (instance mint, NOT a TBox change) | True |
| ex:actor-processor INFERS gdprkg:Actor | True |
| ex:concept-* canonical nodes (UNCHANGED at 7; Art 46 minted none) | 7 |
| ex:actor-* canonical nodes (6 + ex:actor-processor) | 7 |
| canonical concept-/actor- nodes carrying an article suffix (must be 0) | 0 |
| ex:ref-art46 occurrences anywhere in the 6-file union (REWIRED AWAY -> 0) | 0 |
| ex:art46 referencesProvision in-edges (the rewire, from the other side) | 2 |
| ex:art46 in-edge subjects are the two 1(f) Conditions | True |
| referencesProvision CITATIONS on Art-13 subjects UNCHANGED at 8 | 8 |
| referencesProvision scope edges on Art-13 subjects | 3 |
| referencesProvision on Art-13 subjects, TOTAL | 11 |
| referencesProvision on Art-12 subjects UNCHANGED at 49 | 49 |
| referencesProvision CITATIONS on Art-14 subjects UNCHANGED at 11 | 11 |
| referencesProvision scope edges on Art-14 subjects | 16 |
| referencesProvision on Art-14 subjects, TOTAL | 27 |
| no scenario-fixture IRIs present | 0 |
| owl:Nothing members | 0 |
| dangling ex: object IRIs (never a subject across the closed graph) | 0 |

## Recorded non-coverages

These are known limits of frozen query encodings. Each count is what the frozen query
returns; the query was not widened and the graph was not changed to raise it.

- **CQ-C1** filters on obligation, condition and exception types, so the seven
  Permission records do not appear in its rows.
- **CQ-C7** matches temporal conditions by label filters ("at the time", "prior to"); the
  Article 14(3)(c) condition ("at the latest when") is not matched. Article 14 timing is
  verified in full by CQ-A8.
- **CQ-A3** follows `appliesIf` only, as its frozen probe names; the 23 Article 14 duties that
  reach the shared collection-source condition through `notApplicableIf` are not counted.
