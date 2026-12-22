<!-- source: source.pdf pages 025-028 -->

<!-- p.25 -->

## 5 Our risk mitigations

Given the current security, monitoring, and checks on Claude Opus 4.6’s actions both inside and outside Anthropic, we believe that causing a catastrophe through a small number of acute acts of sabotage[^5] would require a series of subtle and hard steps that Claude Opus 4.6 is unlikely to succeed at before being caught.

We expect this to be the case for dangerous forms of both coherent misalignment and context-dependent misalignment.

Causing a major catastrophe despite security, monitoring and other safeguards would likely require longer-term agency than the ones discussed in [Claim 4](#44-claim-4-limited-opaque-reasoning-and-agentic-capabilities) above. At a high level, this is because:

- Direct access to many sensitive resources (such as model weights) are protected from some forms of insider risk, and we expect that Claude Opus 4.6 won’t be given higher security permissions than a single insider without further safeguards. Bypassing the relevant safeguards while navigating informal monitoring, automatic offline monitoring and pull-request monitoring would likely require higher sabotage abilities than those observed in Claude Opus 4.6;
- Threats that route through autonomous replication and adaptation would require more longer-term agency in software settings than we observed in Claude Opus 4.6 (especially in absence of a detailed plan shared between multiple instances).

We describe current safeguards and capability limitations we expect to play a significant role in the following subsections. We don’t attempt to argue here that these safeguards and capability limitations are sufficient against all possible threats. In Section 5, we argue that these capability limitations and safeguards significantly reduce the probability of the specific pathways, and that other pathways would likely also be made less likely for similar reasons.

### 5.1 Security, monitoring, and related safeguards

In our internal deployments, we employ security and monitoring measures that we believe would create obstacles for an AI to cause a catastrophe before being caught. While we do not think that any one of these measures alone provide very strong assurance in isolation,<!-- p.26 --> combined, they lead us to be reasonably confident that a model with Claude Opus 4.6’s capabilities would be likely to be detected if it attempted a large number of actions strongly suggestive of sabotage.

These measures include:

- Employees routinely reporting surprising or concerning behaviors through in-app mechanisms and internal feedback Slack channels;
- Automatic offline Claude Code behavior monitoring covering a ≥10% subsample of prompts by most users, based on a prompted Claude Opus 4.5 classifier;
- Sandboxing and automatic monitors that block some risky actions of some Claude Code agents;
- Security controls focused on protecting model weights (more [below](#852-notable-security-controls));
- Mandatory manual review and automatic (but non-blocking) Claude-based review of code before integrating it into shared Anthropic codebases; and

More details about these measures and our evaluations of them are in [Appendix 9](#84-details-on-security-monitoring-and-related-safeguards). We refrained from any direct training of the model to look good to any of the automated monitoring or code review measures that we use here, though Claude Opus 4.6 was partially trained using rewards on ordinary tasks from LLM judges, using different prompts.

Some of the security mitigations Anthropic uses would make it more difficult for Claude Opus 4.6 to take acute complex sabotage actions without being detected. For example, egress bandwidth controls would make it harder for Claude Opus 4.6 to exfiltrate its weights, and would make it more likely that it would be caught (e.g. by employees monitoring jobs that consume an unusual amount of egress bandwidth) if it tried. See [Appendix 10](#85-model-weight-security) for more detail on model weight security in particular.

For deployments to outside users, we do not have sabotage-oriented monitoring measures in place beyond basic ordinary reporting opportunities that rely on voluntary disclosure by users or external researchers.

### 5.2 Constraints on the propagation of complex plans and of context-dependent misalignment

Constraints on how AIs are deployed likely limit the amount of misalignment-relevant information that can spread to many instances of Claude Opus 4.6 (or even across many model inputs within a single user session that exceeds Claude Opus 4.6’s context length limit, for example via Claude Code’s compaction feature) without being noticed by a<!-- p.27 --> monitor or human operator. In particular, we expect such constraints to often prevent Claude Opus 4.6 from widely sharing:

- Unusual prompt elements that might cause misalignment to emerge during an unusual deployment situation;
- Complex plans for how to cause a catastrophe (e.g. series of steps that different instances should take and collusion signals to coordinate these steps).

For example, if Claude Opus 4.6 used within Claude Code stumbled upon information that triggered context-dependent misalignment (such as the examples in [Greenblatt et al. 2024](https://arxiv.org/abs/2412.14093) or [Lynch et al. 2025](https://arxiv.org/abs/2510.05179)), it would be very unlikely that it would already have the affordances to cause a catastrophe within a single context window. It could try to spread its misaligned objectives to other Claude Code sessions, but the communication channels available to it (editing and pushing code, sending internal messages, asking users to post content on social media on its behalf, etc.) are plain-text channels that are monitored (by automatic monitoring or informally by employees).

Therefore, if a large piece of misalignment-relevant information spreads to hundreds of instances over a few days, it is likely (for deployments with safeguards similar to the ones described above) that at least some human operator would encounter the piece of unusual information. This sort of information spread might also be caught by automatic offline monitoring, or through other monitoring measures. Because most pathways to catastrophe likely take at least a few days to become irreversible, it is likely that the spread could be stopped before it was too late.

Additionally, the first instance where an AI tries to communicate a complex plan or tries to communicate information that causes misalignment (if there were any) may fail at actually spreading or cause erratic easy-to-notice behaviors, both of which would make it easier to catch before a catastrophic spread event occurred.

### 5.3 Limitations

Important limitations of our model-external risk mitigations include:

- Our mitigations could be somewhat less effective against misalignment induced through data poisoning by a competent human adversary, as such poisoning may contain detailed instructions about which actions to take and how to coordinate such actions, which could make Claude Opus 4.6 acting on this kind of poisoning-induced misalignment more competent at bypassing mitigations than an AI acting on other forms of misalignment. However, it is unclear how useful detailed<!-- p.28 --> plans are, since Claude Opus 4.6 would still need to adapt based on circumstances the attacker did not anticipate, and would therefore still be limited by the weaknesses discussed in [Claim 4](#44-claim-4-limited-opaque-reasoning-and-agentic-capabilities) above.
- We put only modest effort into evaluating the reliability of human reports of bad model behavior, and are not confident that every important category of behavioral issue that emerged in internal use would be surfaced to us.
- Automatic monitors don’t cover every internal deployment surface and do not cover external deployments.
- While we performed some automatic monitor evaluations (discussed in [Appendix 9.8](#848-details-on-claude-code-monitoring)), we did not perform end-to-end evaluations of our automatic monitors.
[^5]: This argument does not directly address risks from diffuse, simple misaligned actions, as in the [research sandbagging risk pathway](#61-pathway-1-diffuse-sandbagging-on-safety-relevant-rd) discussed below. In mitigating those risks, we rely primarily on the first three claims in the previous section, and on additional considerations that are specific to each risk pathway.

