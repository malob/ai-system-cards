<!-- source: source.pdf pages 018-019 -->

<!-- p.18 -->

## 4 Looking forward

Despite the uncertainty described in the previous section, we are optimistic that more confident risk assessments are possible with sufficient time and resources. We are currently focused on several improvements that we believe will reduce risk and make this possible.

**Strengthening our monitoring and control claims.** Although we are far from certain about the long term, we think there is a good chance that we will be able to reliably detect harmful actions in current and future models with sufficiently capable and aligned monitors and comprehensive controls. Improving both our mitigations and our ability to confidently assess them is therefore a top priority. Specifically:

- We are actively working to close coverage gaps and loopholes in our monitoring and controls, with the goal of making them robust against our risk pathways, starting with rogue internal deployments. Some of these loopholes were discovered by METR embedded evaluators.
- We are building more diverse control monitorability evaluations that cover all of our priority risk pathways. Our goal is for these evaluations to accurately reflect how difficult it would be for a model to succeed at each pathway, given our actual production mitigations. We have made progress on this and have built initial versions of several additional evaluations.
- We are improving the quality of our monitoring systems and actively investigating the phenomenon of whistle-swallowing ([Section 5.2.1](#521-metagaming-and-whistle-swallowing)) and related behaviors to measure any impact they have on the reliability of our monitors in production.

**Strengthening our alignment assessments.** Although we have identified limitations in our claims based on alignment assessments, we consider these assessments to be a fundamental layer of our risk assessment. We are continuously improving these processes. For example:

- We are developing new adversarially designed model organisms to stress-test the reliability of our alignment evaluations, as we have done for some previous risk reports. This project is in its early to middle stages.
- We are investigating the extent to which evaluation awareness influences alignment-relevant behavior. We are also actively developing techniques to inhibit this awareness, such as neuron ablation (see [Section 5.2.2](#522-inhibiting-evaluation-conditioned-alignment-during-alignment-evaluations)). This is in addition to ongoing work to make our alignment evaluations more realistic and more representative of the internal deployment distribution.

**Strengthening our “safety of training” claims.** Being able to demonstrate that a training process is safe is a more ambitious target, and doing so with high confidence may require<!-- p.19 --> breakthroughs in our scientific understanding of LLM generalization. Nonetheless, we believe that we can make significant operational and empirical progress toward this goal. We have a rapidly growing effort to clean up our RL environments and pretraining data. For upcoming models, we are building better evaluations and red-teaming for our pretraining filters, and we expect to further improve our stress-testing of environment quality and RL monitoring. We have begun efforts to assess each substantial new algorithmic advance for its effects on alignment and monitorability before we use it in training. These assessments feed into the broader risk assessments that we now review before frontier RL runs (see Section [5.6.1](#561-risk-assessment-for-rl-training)).

See Section 3.2 of our [AI R&D Risk Update](https://anthropic.com/dec-2026-aird-risk-update) for more detail on the broader safety efforts we are undertaking, including pacing frontier AI development to allow more time for these kinds of mitigations.
