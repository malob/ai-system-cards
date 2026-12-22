<!-- source: source.pdf pages 007-008 -->

## 4 Risk assessment methodology

For an AI model to cause harm via one of our risk pathways, it must attempt the harmful action, and the action must succeed. To estimate overall risk, we separately assess **alignment** (estimating the risk of Claude Mythos Preview attempting any of these actions), and **monitoring and security** (estimating the risk that such attempts might succeed despite our mitigations). These assessments form the two pillars of our overall risk estimate.

Our alignment and monitoring and security risk assessments draw on evidence from several sources, often independent:

- **Alignment risk assessment:** integrates evidence from our alignment audit, pilot internal usage, training data monitoring and environment evaluation, experience with prior models, and covert capabilities evaluations into an overall picture of Mythos Preview’s observed propensities and our confidence in the reliability and completeness of these observations.
- **Monitoring and security risk assessment:** integrates evidence about the design of our monitoring and security systems, their effectiveness and coverage, and covert capability evaluations into an overall picture of our ability to detect and prevent harmful actions by Mythos Preview, should they be attempted.

<!-- p.8 -->

The body of the report proceeds as follows:

1. We present evidence that is relevant to our alignment and monitoring and security risk assessments.
2. We integrate this evidence into an overall conclusion for each pillar.
3. We apply these conclusions specifically to each risk pathway.
4. Finally, we report an overall risk assessment.
