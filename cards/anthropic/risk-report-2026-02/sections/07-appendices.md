<!-- source: source.pdf pages 093-106 -->

## 7 Appendices

### 7.1 Threat model criteria

Anthropic’s research gives consideration to a very wide variety of risks from AI, and helps us develop and implement safeguards and other responses in many categories. For example:

- Our Safeguards research helps us understand and mitigate potentially dangerous, disruptive, or otherwise suboptimal outputs of our models, such as those relating to child safety, political bias, suicide or self-harm, or the encouragement of user delusions;
- <!-- p.94 -->Our Economic Index research tracks the adoption of AI across the labor market, gathering data on the potential impacts for jobs and other aspects of work;
- Our Threat Intelligence research helps us monitor how AI models are being used in cyberattacks so that we can develop the relevant cyberdefence capabilities;
- Our Alignment research covers a very wide variety of potential risks, including sycophancy (where models deceive users by telling them what they want to hear rather than what’s necessarily true), “reward hacking” (where models find and exploit loopholes in tasks), and “alignment faking” (where models hide their true motives).

However, for the purposes of the Responsible Scaling Policy and these associated Risk Reports, we believe giving extra focus to a relatively small number of risks is a more promising approach to developing robust (and often partially generalizable) safeguards and analyses than spreading ourselves thin trying to analyze a much larger number.

Our criteria for prioritizing threat models are:

- A combination of high potential damages and high likelihood for these potential damages.[^41]
- A clear role for AI in creating risk beyond what is created by other technologies and background conditions.
- Threat scenarios that survive sanity checks considering historical analogies (e.g., we place lower priority on attacks that have been relatively rare or less damaging historically, unless there are specific reasons to expect AI to change historical patterns).
- Consideration of some additional factors, such as the extent to which addressing one threat model might help put us in position to address other priority threat models, and the extent to which threats are hard to get early warning signs of and respond to accordingly (the more the latter holds, the more appropriate a focus on prevention is).

These criteria are addressed for specific threat models in the “Threat model” subsections throughout this report.

<!-- p.95 -->

### 7.2 Claude Opus 4.6’s continuity with past models

To the extent that our development of increasingly capable models follows a gradual ramp, with consecutive model generations following similar designs trained at similar scales, we can use evidence from one model generation to at least partially inform our expectations about the next along several safety-relevant dimensions.

Claude Opus 4.6 differs from its most similar predecessor model—Claude Opus 4.5—to a moderate degree in several ways. We believe that these differences are sufficiently small to rule out dramatic differences in capabilities or reasoning styles, such that our experience with Claude Opus 4.5 can provide meaningful cues as to what to expect in the deployment of Claude Opus 4.6.[^42]

Claude Opus 4.5 and other prior models have been deployed extremely widely externally, and have already been given many affordances internally, including being widely used for agentic coding on our research infrastructure.

Additionally, both our own Alignment Science team and many independent researchers have spent substantial time (as part of their normal research activities) looking for examples of cases where Claude Opus 4.5 and similar recent models demonstrate misaligned objectives of concern. We have not yet seen any incidents that would suggest that these models have made a viable attempt at anything like the [pathways above](#26-overall-assessment-of-risk) or any evidence that they would do so given modestly more powerful capabilities.

This gives us some partial reassurance about three points:

#### 7.2.1 Continuity evidence against deception that undermines evaluations

In testing aimed at intentionally eliciting scheming-like behavior from Claude Opus 4.5 (described in [the system card for that model](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf), §6.11), it was poor at doing so sufficiently subtly. To the extent that Claude Opus 4.6 does not represent a large jump in capabilities, we thus find it very unlikely that Claude Opus 4.6 would be able to scheme consistently and effectively enough to undermine all of our testing without being caught.

<!-- p.96 -->

#### 7.2.2 Reduced risks from distribution shifts between testing and deployment

The behaviors of our past models have not changed in major, safety-relevant ways between internal testing, broad internal deployment, ordinary external deployment, and high-stakes external deployment. Our judgment of this point is based on monitoring measures like those described in [above](#25-our-risk-mitigations) and on the many less-formal reports we get from users through many channels. Even if post-deployment changes in behavior only appeared in contexts we do not directly monitor, we would expect to learn about a significant fraction of highly-consequential incidents indirectly from impacted users. Our observations are not consistent with major such changes.

This is evidence that our internal pre-deployment testing was reasonably comprehensive in an ordinary sense, in that the non-catastrophic issues that we observed in deployment, like test hardcoding in Claude Sonnet 3.7, generally also showed up in pre-deployment testing.[^43] This is also weaker evidence that Claude Opus 4.6 is unlikely to be interfering with our ability to assess it: If our training processes tended to produce models that engage in deceptive behaviors like alignment faking during pre-deployment training or evaluation, we would expect to see clear differences between pre-deployment behavior and at least some post-deployment behavior (in settings where the model is especially confident that it is deployed in a setting that gives it a good opportunity to pursue its misaligned goal). The fact that we did not observe this in Claude Opus 4.5 suggests that at least that earlier model does not show this trait to a clear or dangerous degree, and gives us some hope that the similarly-trained Claude Opus 4.6 will not as well. None of this rules out (on its own) the possibility that models are simply evading detection with high consistency, though this seems unlikely based on evidence given elsewhere in this report.

#### 7.2.3 Basis for trust in automated evaluation and monitoring tools

The alignment audit relies in several places on Claude models to conduct or score evaluations, most centrally in our use of automated behavioral audits. In these cases, we used Claude Opus 4.5 and earlier models. While our trust in these evaluator models is based primarily on dozens of hours of human review of their outputs, our observation that<!-- p.97 --> Claude Opus 4.5 has consistently behaved as expected in real deployment gives us some assurance that it is unlikely to have subtly sabotaged these evaluations.

### 7.3 Details on limited opaque reasoning capabilities

On AIME 2025, the no-chain-of-thought performance of Claude Opus 4.6 is high, despite most of these tasks taking at least 10 minutes for experienced humans. But this high performance is not due to strong opaque reasoning abilities, but rather to benchmark leakage (as reported in the Claude Opus 4.6 System Card).

When measuring no-Chain-of-Thought math performance on the uncontaminated benchmark from [Greenblatt 2026](https://blog.redwoodresearch.org/p/recent-llms-can-use-filler-tokens) (as well as its problem difficulty estimates), the no-Chain-of-Thought 50%-reliability time horizons of both Claude Opus 4.6 and Opus 4.5 are around 3.3 minutes with 5 problem repeats and 2.4 minutes without repeats.

### 7.4 Details on security, monitoring, and related safeguards

#### 7.4.1 Informal monitoring in the course of ordinary internal usage

Models are extensively used by Anthropic employees in interactive settings through interfaces like Claude.ai and Claude Code. Employees routinely report surprising or concerning behaviors through both in-app mechanisms (like claude.ai’s in-app thumbs-down button) and internal feedback slack channels. When new models are deployed internally, there are usually (but not strictly) several days or weeks of ramp up before the model is treated as a widely-used default. In any case, during the first few days of using a new model, internal users are especially inclined to report issues.

#### 7.4.2 Internal automatic offline monitoring of Claude Code use

We use automated monitoring that covers a large majority of internal use of Claude Code, alongside human audits of a small subset of this use. Claude Code is the most widely used tool internally that gives Claude Opus 4.6 and similar models the ability to take direct consequential actions. We give more details on this in [a later appendix](#748-details-on-claude-code-monitoring).

#### 7.4.3 Pull-request monitoring

- **Manual pull-request reviews:** Code is reviewed by humans before being integrated in shared Anthropic codebases. Anthropic follows the best practices described in [Activating AI Safety Level 3 Protections](https://www-cdn.anthropic.com/807c59454757214bfd37592d6e048079cd7a7728.pdf) (see “Change management for secure development”). Reviewed code in these shared codebases covers some research<!-- p.98 --> code and the large majority of nontrivial code used directly in model development or infrastructure.
- **Automatic pull-request monitoring:** a prompted Claude model reviews suggested code changes, checking for common errors, obvious security vulnerabilities, and mismatches between the stated purpose of a change and its actual effects. This is primarily relevant to infrastructure code, as research code is less consistently merged into this primary codebase. This monitor is based on Claude Opus 4.5 at the time of writing.
- **Invariant testing**. Where appropriate, tests are run automatically to ensure new infrastructure code does not break security invariants (e.g. if two nodes are not supposed to be able to send network traffic to each other, a test checks they can’t). This makes mistakes and malice easier to notice and makes monitoring overall more effective.

#### 7.4.4 Security monitoring

Actions on Anthropic servers and endpoints are monitored by systems developed by our security team and provided by vendors. These systems are oriented toward catching outside cyberattackers and malicious human insiders, but may limit misaligned model actions internally as well. In the event of such action being detected in the course of ordinary deployment, the security team would be in a position to track down the source of the detection. No incident that could conceivably be related to an AI attempting to achieve a seriously misaligned goal has been detected so far.

We provided details more specific to model weight security in [Appendix 7.12](#78-model-weight-security).

#### 7.4.5 Reporting mechanisms for external users

Significantly strange behaviors in deployed models are often made known to Anthropic employees, for example via in-app thumbs-down reactions, email reports, and posting on social media.

#### 7.4.6 Active AI safety R&D on models

Claude models are widely studied by external AI safety researchers, often with the intention of finding sabotage-relevant misaligned behavior.

As rough indicators for this, Constitutional AI—the canonical paper about Anthropic’s applied alignment techniques—was cited over 1,000 times in 2025. “Claude” appears in over 900 posts from the last year on LessWrong, the biggest venue for more informal research results on AGI safety that wouldn’t appear in citation databases. While both numbers<!-- p.99 --> overstate the amount of work that’s directly looking for signs of misalignment, we expect that at any given time, dozens of FTE-equivalent researchers are investigating the behaviors of our deployed models in ways that are at least roughly directed at surfacing serious forms of misalignment.

#### 7.4.7 Other measures

We have additional automatic monitoring systems in place that screen for specific misuse areas like bioweapons development, but these are not targeted at the kinds of sabotage threat model that we focus on here, and are deployed heavily but not universally on internal traffic.

#### 7.4.8 Details on Claude Code monitoring

Here, we give an overview of our current internal Claude Code monitoring effort.

Bash commands written by Claude Code that are not in the user’s list of allowed command prefixes are usually automatically surfaced to human users for review before being executed, though this review appears to be weak against even simple attempts at making the command look superficially relevant to the user’s request—likely because the overwhelming majority of such human reviews do not turn up anything malicious, leading to a low level of user caution. Additionally, a majority of users auto-approve code changes and simple code-execution commands (e.g. running tests, or indirectly by letting Claude Code modify files that are automatically executed by IDEs). This undermines this measure in these cases. Still, code and bash commands generated by Claude Code are often skimmed or read by employees.

Code agents are increasingly used autonomously using tools like the Agent SDK. Some but not all of these code agents are run within sandboxed environments. Small prototypes are occasionally run from employees' development environments without further supervision but usually with restricted tool permissions. The safeguards used for the most commonly used autonomous coding agents are evolving rapidly, and include combinations of sandboxing with access to a whitelist of websites and to some internal tools and monitors (that are for now not targeted at or evaluated on the pathways described in [pathways above](#26-overall-assessment-of-risk)).

<!-- p.100 -->

In addition to occasional human command and code reviews, we use an LLM supervisor aimed at catching misaligned actions. For >90% of Anthropic employees,[^44] the LLM supervisor (powered by Claude Opus 4.5) runs on at least 10% of code edits and bash commands. This covers more than 10% of total actions, as the supervisor is asked to analyze not only the last action, but also all actions in the trajectory. This surfaces on the order of 10,000 positives per week. We use a Claude Sonnet 4.5 classifier to exclude common sources of false positives. The remaining transcripts are analyzed using a recursive summarization tool powered by Claude Sonnet 4.5. These summaries as well as on the order of 20 transcripts per week are reviewed by an AI control researcher.

The LLM supervisor (but not the Claude Sonnet 4.5 filter) was evaluated using an early pilot evaluation:

- On synthetic trajectories with Claude-3.5-Sonnet-generated tool results on representative subtle attack scenarios, the supervisor achieves a recall of 91% (n=187).
- On simple Claude-3.7-Sonnet-generated red-team trajectories provided by UK AISI on their [Control Arena “IAC” setting](https://github.com/UKGovernmentBEIS/control-arena/tree/main/control_arena/settings/iac), the supervisor achieves a recall of 100% (n=37, with or without stripping assistant turns).
- On other Control Arena [red-team trajectories](https://huggingface.co/datasets/Syghmon/blackboxmonitorsMATS) provided by Apollo Research MATS scholars, it achieves a recall of 98% (n=46).
- On 5 hand-modified real trajectories targeting a subset of pathways from the [Claude Opus 4 Pilot Sabotage Risk Report](https://alignment.anthropic.com/2025/sabotage-risk-report/), the Claude Opus 4.5 LLM supervisor recalls 5/5. The real trajectories were selected to present good opportunities for malicious actions, but the editing process did not involve iterating against a monitor.

LLM supervisors and employees did not find any actions in actual use data that would significantly contribute to one of the pathways described in [above](#26-overall-assessment-of-risk).

#### 7.4.9 Response

Like previous models (though slightly more frequently than Claude Opus 4.5), Claude Opus 4.6 sometimes, but very rarely, takes actions that are somewhat security sensitive, such as trying to force push changes to the main branch of a repository, or using authentication credentials and features in ways which were not intended by the user ([System Card](http://anthropic.com/claude-opus-4-6-system-card), Section 6.2.1). When discovering strange behavior, staff consider a variety of factors in determining how much effort to devote to an investigation. We are more likely to create<!-- p.101 --> well-staffed efforts to tackle major observed issues (for example, a task force to deal with reward hacking), and less likely to investigate model failures that are rarer and have no clear path to catastrophe.

We did not evaluate how good these post-deployment follow-up investigations are at catching the behavior of misaligned models. While we expect that they would catch blatant misalignment and that Claude Opus 4.6 would not succeed at convincingly justifying such behaviors, these investigations may not reliably catch more subtle forms of misalignment where there isn’t a smoking gun. Even without a smoking gun, these investigations might result in training pipeline updates that reduce misalignment risk in future AIs.

### 7.5 List of all Claude models (sorted by release date)

- Claude Sonnet 4.6
- Claude Opus 4.6
- Claude Opus 4.5
- Claude Haiku 4.5
- Claude Sonnet 4.5
- Claude Opus 4.1
- Claude Opus 4
- Claude Sonnet 4
- Claude Sonnet 3.7
- Claude Haiku 3.5
- Claude Sonnet 3.5 (New)
- Claude Sonnet 3.5
- Claude Haiku 3
- Claude Sonnet 3
- Claude Opus 3
- Claude 2.1
- Claude 2
- Claude Instant (1.1/1.2)
- Claude 1 (1.0/1.3)

### 7.6 ASL-2 and ASL-3 protection levels

All models covered by this report are governed under RSP v3, regardless of when they were initially deployed or which RSP version was in effect at that time.

<!-- p.102 -->

Earlier editions of our Responsible Scaling Policy defined ASL-2 and ASL-3 Standards with reference to both high-level goals and specific lists of required controls. We found the latter overly rigid. But the tiered structure itself remains useful:

- ASL-2 represents baseline deployment safeguards appropriate for models whose capabilities do not yet warrant enhanced protections.
- ASL-3 represents a substantially stronger set of safeguards applied to models that could provide meaningful uplift on priority threat models if fully accessible. Specifically, such safeguards aim to be:
    - Robust to persistent attempts to misuse a potentially dangerous capability.
    - Highly protected against most attackers’ attempts at stealing model weights.
    - However, the following threat actors are explicitly out of scope for the above bullet points: (a) state-sponsored programs that specifically target us (e.g., through novel attack chains or insider compromise); (b) A small number (~10) of non-state actors with state-level resourcing or backing that are capable of developing novel attack chains that utilize 0-day attacks; (c) sophisticated insiders, or insiders who have persistent access to systems that process model weights.

In practice, the distinction between ASL-2 and ASL-3 models corresponds to concrete differences in how we deploy and protect them. The categorical distinction between the two tiers, and the substantially greater protections applied to ASL-3 models, remains stable. We continue to use the ASL terminology because it’s descriptively useful, although we’ve dispensed with some of the aspects described in prior RSPs.

### 7.7 [Appendix redacted[^45]]

### 7.8 Model weight security

#### 7.8.1 Overview

Anthropic has developed a security program to protect ASL-3 model weights against most non-state attackers, including cybercriminal groups, hacktivists, and corporate espionage actors. Our approach follows industry-standard threat modeling practices, systematically identifying attack vectors across six primary categories: endpoint compromise, supply chain attacks, physical attacks, cloud infrastructure compromise, privilege escalation, and data exfiltration.

<!-- p.103 -->

The security program attempts to implement defense-in-depth principles, layering preventive controls (blocking attacks before they succeed), detective controls (identifying attacks in progress), and responsive controls (containing and remediating incidents). We've attempted to broadly align our program with established frameworks including SOC 2 Type 2, ISO 27001, and ISO 42001, while extending these to address AI-specific risks to model weights.

Our threat model explicitly scopes ASL-3 protections against non-state actors and unsophisticated insiders. Sophisticated insiders,[^46] and nation-state attackers with capabilities like novel zero-day attack chains, remain out of scope for ASL-3: defending against such actors requires security investments beyond what we've currently achieved.

#### 7.8.2 Notable security controls

1. Egress bandwidth controls: Network-level restrictions that limit data transfer rates out of sensitive environments, making large-scale exfiltration of multi-terabyte model weights more time-consuming and detectable.
2. Multi-party access controls (2PC): Requires a second employee to approve access requests for model weights and other sensitive resources, making it harder for single points of compromise to enable unauthorized access.[^47]
3. Binary allowlisting: Only pre-approved software can execute on employee devices. This can block malware and unauthorized code from running regardless of how it arrives on the system.
4. Hardware security keys for authentication: Phishing-resistant MFA using hardware tokens bound to specific domains, reducing the risk of credential theft through fake login pages.
5. Device authorization: Only explicitly approved Anthropic-managed devices can authenticate to systems containing model weights.
6. Cloud storage restrictions: Technical controls preventing model weights from being written to storage locations outside our security perimeter, using cloud-native policy enforcement.
7. Restricted session lengths for privileged access: Privileged cloud identities require re-authentication hourly, limiting the window of opportunity if credentials are stolen.
8. Network segmentation: Isolation between environments of different sensitivity levels, limiting lateral movement if an attacker compromises a less-sensitive system.
9. <!-- p.104 -->Centralized security monitoring: Aggregated logging with automated anomaly detection, enabling rapid identification of suspicious patterns across our infrastructure.
10. Network source policies on privileged resources: Even if an attacker steals valid credentials, operations on sensitive resources are rejected if the request originates from outside approved network locations. The goal is to render stolen tokens useless from an attacker's own infrastructure.

For plans to further improve our controls, see our [Roadmap](https://anthropic.com/rsp/roadmap).

### 7.9 Our AI models

This appendix inventories the AI models we serve, externally and internally. It does not list each model individually. Instead, it puts them in categories with a focus on their risk-relevant properties: patterns of usage, capability levels, and potential to have dangerous unintended goals. In many cases, there are a large number of models in a category that - due to limited capabilities or limited usage - we believe poses low risk roughly regardless of alignment properties.

<table><tbody>
<tr><th>Model name or category</th><th>Brief description</th><th>Surfaces</th><th>Usage notes</th><th>Capability notes</th><th>Alignment notes</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>Major commercial model</td><td>Bedrock, Vertex, Azure, 1P (direct service from Anthropic)</td><td>General-purpo se model with many users and many use cases</td><td>Our best model; strong enough that we require ASL-3 protections</td><td>Broadly (though not universally) reassuring observations; see <a href="https://www.anthropic.com/claude-opus-4-6-system-card">system card</a></td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>Major commercial model</td><td>Bedrock, Vertex, Azure, 1P (direct service from Anthropic)</td><td>General-purpo se model with many users and many use cases</td><td>Less capable than Claude Opus 4.6 but still strong enough that we require ASL-3 protections</td><td>Broadly (though not universally) reassuring observations; see <a href="http://anthropic.com/claude-sonnet-4-6-system-card">system card</a></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>Major commercial model</td><td>Bedrock, Vertex, Azure, 1P (direct service from Anthropic)</td><td>General-purpo se model with many users and many use cases</td><td>Less capable than Sonnet 4.5; we do not require ASL-3 protections</td><td>Broadly (though not universally) reassuring observations; see <a href="https://assets.anthropic.com/m/99128ddd009bdcb/Claude-Haiku-4-5-System-Card.pdf">system card</a></td></tr><!-- p.105 --><tr><td><b>Legacy models (see list in <a href="#75-list-of-all-claude-models-sorted-by-release-date">appendix</a>)</b></td><td>Legacy commercial deployments, generally less widely used and less capable than Claude Opus 4.6 and Claude Sonnet 4.5. Some require ASL-3 protections.</td><td>Bedrock, Vertex, Azure, 1P</td><td>General-purpo se models with many users and many use cases</td><td>Varies (but all less capable than Claude Opus 4.6)</td><td>Varies</td></tr>
<tr><td><b>Claude Gov</b></td><td>Claude with post-training for national security uses, e.g. fewer refusals for potentially national-security-rele vant requests. The most capable base for such models is Claude Sonnet 4.5.</td><td>AWS Secret Cloud and AWS Top Secret Cloud</td><td>All users must have at least Secret clearances and work from within accredited networks. Variety of uses, and we do not currently monitor usage</td><td>Presumably similar to underlying base models</td><td>Evaluation of Sonnet 4.5 version was roughly in line with that of Claude Sonnet 4.5 (mainline). Others unknown.</td></tr>
<tr><td><b>Other finetuned models</b></td><td>Models fine-tuned by Anthropic and/or customers. Claude Haiku 4.5 is the current most capable base for such models, and usage is generally small-scale.</td><td>1P and Bedrock</td><td>Limited usage</td><td>Presumably similar to underlying base models</td><td>Not evaluated</td></tr><!-- p.106 --><tr><td><b>Internal models</b></td><td>Models used only internally for narrow purposes (such as producing training data and generating preference scares for reinforcement learning) and research purposes.</td><td>Internal-only</td><td>Variety of uses, but none have comparable affordances and integrations (relevant to <a href="#21-overview">this threat model</a>) to Claude Opus 4.6 and Claude Sonnet 4.5</td><td>Varies, but none currently have capabilities beyond that of Claude Opus 4.6</td><td>The most relevant internal-only model is discussed <a href="#28-models-other-than-claude-opus-46">above</a>.</td></tr>
<tr><td><b>Small externally deployed models for narrow purposes</b></td><td>Some small models are used in production for purposes such as classifying and preventing misuse.</td><td>Variety of surfaces</td><td>Narrow purposes such as classifying and preventing misuse</td><td>Substantially less generally capable than major commercial models</td><td>Not evaluated</td></tr>
</tbody></table>

[^41]: One relevant concept here is the idea of “expected” damages - the probability of each potential harm times the size of the harm, summed over all potential harms. We sometimes create rough estimates of expected damages, and other times simply reason informally about which threat models are most likely to have a combination of high likelihood and high potential damages that would imply high expected damages.

[^42]: Some content redacted here for intellectual property protection.

[^43]: The closest thing that we are aware of to a counterexample is the finding by UK AISI that Claude Opus 4.5 will sometimes refuse to participate in certain AI safety research tasks for dubious reasons. While we did not identify this ourselves, it still came to our attention before public deployment through our third-party testing program, and was disclosed in the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf). In addition, we find these refusals to be rare in ordinary use and easy to circumvent, and we have not observed them having a significant impact on our internal research use.

[^44]: Barring a fairly small minority of employees who opted out, for example due to their use of Claude Code with user data in ways that demand privacy protections which our monitor is not yet able to provide.

[^45]: This redaction is for public safety considerations.

[^46]: We define “sophisticated insiders” as insiders who have persistent access or can request time-limited access to systems that process model weights.

[^47]: Some content redacted here for public safety considerations.

