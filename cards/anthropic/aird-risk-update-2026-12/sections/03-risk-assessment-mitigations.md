<!-- source: source.pdf pages 017-023 -->

<!-- p.17 -->

## 3 Risk assessment and mitigations

### 3.1 Risk assessment

Our [August Risk Report](https://anthropic.com/aug-2026-risk-report) addresses the following threat model:

> **The threat:** We believe that AI models could, in the next few years, have a broad range of capabilities that exceed human capabilities. In particular, most or all of the work needed to advance research and development in key domains—from robotics to energy to cyberwarfare to AI R&D itself—may become automatable.
>
> If this is correct, there could be enormous benefits, but these benefits would come with several distinct but related concerns:
>
> 1. Sufficiently rapid progress in some areas of technology could change power structures both within and between nations. For example, if an authoritarian regime built a self-reinforcing lead in AI over the rest of the world, this lead could compound into a major advantage in science and technology—which could in turn translate to very sudden and disruptive advances in the ability to wage war, surveil citizens, and/or wield extremely powerful technology over the long term.
> 2. If AI models develop [dangerous goals](https://www.anthropic.com/research/agentic-misalignment) while heavily automating R&D in key domains, they may cause unbounded harm—up to and including humanity losing control over civilization entirely—by leveraging novel technology and their access to it.
> 3. If AI can be used to automate AI R&D itself, the result may be extreme acceleration in AI progress, putting a very broad set of risks on the table, including but not limited to those discussed in [the rest of the Risk Report].

This section gives brief updates on how we see the above three risks in light of the growing levels of automation and acceleration of AI R&D that we have observed and expect in the future.

At a high level, we have crossed this threshold sooner—and with *less* generally capable AIs—than we had expected. We believe our AI systems do not *fully substitute* for our Research Scientists and Research Engineers, and they have many other weaknesses relative to humans in their general capabilities. However, their ability to autonomously execute on<!-- p.18 --> particular tasks that are helpful for AI R&D—for example, designing and running experiments—has made them a major accelerant in this domain, and we see early signs of fully autonomous end-to-end work on some forms of R&D progress.

As a result, we believe the *immediate* risks from AI systems are generally moderately lower than we previously expected they would be at the time of crossing this threshold. However, we now believe these risks are best described as generally “uncertain” rather than as “low,” though we also believe that describing them as “medium” or “high” would be an exaggeration.

On the specific risks listed above:

> Sufficiently rapid progress in some areas of technology could change power structures both within and between nations. For example, if an authoritarian regime built a self-reinforcing lead in AI over the rest of the world, this lead could compound into a major advantage in science and technology—which could in turn translate to very sudden and disruptive advances in the ability to wage war, surveil citizens, and/or wield extremely powerful technology over the long term.

We believe the most important risk in this category is the possibility that threat actors might use our AI systems (whether through product surfaces[^9], compromised internal access, or stolen weights) or our compute multipliers (via leaked or stolen intellectual property) to accelerate their own AI progress. If these actors, once accelerated, proceeded rapidly to much more powerful AI systems, the result could be the sort of geopolitically destabilizing technological lead described above and/or severe loss-of-control incidents. Dramatic acceleration of threat actors beyond the reach of democratic governments could also make it much harder for policymakers to pace the global frontier of AI development effectively. It’s hard to say how the acceleration Anthropic derives from our AI systems compares with the acceleration threat actors might derive, but it broadly seems increasingly important to take precautions against this possibility (through strong security measures and strong safeguards against distillation and frontier AI R&D for externally deployed models).

It is also possible that our models could have relevant capabilities in other domains of R&D. We have begun building evaluations to assess this, but have not yet settled on a policy about how much information about these evaluations we will publish. Unlike analysis of risks from misaligned AI, public analysis of how threat actors might use our systems for<!-- p.19 --> military or otherwise geopolitically destabilizing purposes will very often not be in the public interest, as it may serve as an advertisement and guide for such threat actors to cause harm.

As discussed below, we have made—and expect to further make—rapid progress on mitigations against misuse by even the most sophisticated threat actors. With this in mind, and with what we know of our models’ capabilities, we think it would be an exaggeration to call risks “medium” or “high,” but we lack the confidence to call them “low.”

> If AI models develop dangerous goals while heavily automating R&D in key domains, they may cause unbounded harm—up to and including humanity losing control over civilization entirely—by leveraging novel technology and their access to it.

We believe risks from our current models remain low on this front: we believe our models remain sufficiently monitorable and lacking in the most dangerous forms of misalignment, although it is now difficult to argue these risks are low with the level of rigor we would prefer. We discuss these considerations further in [our Alignment Risk Update](https://anthropic.com/dec-2026-alignment-risk-update).

However, we believe this situation could change substantially (and potentially rapidly) in the coming months. A slower rate of capability progress, potentially through [deliberate pacing](https://darioamodei.com/post/we-must-pace-the-frontier-part-2), would give us more time to implement and validate mitigations and develop a clearer scientific understanding of some of these risk factors. Without it, we are not confident that we will continue to assess this risk as low in future risk reports.

> If AI can be used to automate AI R&D itself, the result may be extreme acceleration in AI progress, putting a very broad set of risks on the table, including but not limited to those discussed in [the rest of the Risk Report].

We do not plan to pursue maximum-speed acceleration ourselves, and we intend to increase our caution and slow our rate of development as needed to avoid excessive levels of risk. But we believe that substantial further acceleration might become technically feasible in the next 3–12 months, especially if further progress overcomes bottlenecks on reliability and model judgment on hard-to-specify tasks in parts of the training process where human involvement is currently necessary. However, absent a deliberate and industry-wide pacing of the rate of AI progress, further scaling or targeted research could remove these bottlenecks, possibly abruptly.

<!-- p.20 -->

### 3.2 Current and forthcoming risk mitigations

This section describes some steps we are taking to reduce the risks of rapid AI development described above. Most of these mitigations are also described in the recent essay [We Must Pace the Frontier, Part 2](https://darioamodei.com/post/we-must-pace-the-frontier-part-2).

#### 3.2.1 Delaying our next major pretraining run

On the model training roadmap we set out earlier this year, which would have been optimal for maximizing the rate of internal capability progress, we would have already begun training a new frontier base model that we would expect to bring a substantial increase in capabilities. We have chosen to delay this training run by at least six weeks, from November 2026 to January 2027, primarily in order to allow time for us to strengthen the security measures protecting its model weights and to make general progress on alignment. We may extend this delay further if we are not satisfied with our progress by January.

We have not paused smaller-scale R&D, sub-frontier or experimental pretraining runs, or post-training of existing base models. We expect smaller-scale R&D will permit us to make up some—though far from all—of the delay. Post-training may also produce meaningfully more capable models, subject to ongoing risk assessments. At higher levels of capability without sufficiently strong mitigations, it could make sense to pause all internal R&D rather than just frontier training, in order to avoid an overhang of compute multipliers.

#### 3.2.2 Allocating additional staff to risk mitigation work

In recent months, we moved dozens of technical employees, primarily from reinforcement learning (RL), pretraining, and inference, to alignment, security, monitoring, and safeguards projects for the indefinite future, and we are now moving over 100 more. This constitutes a substantial fraction of those teams and includes several of our most senior capabilities team leads. The current moves are organized into distinct, prioritized project areas, including work on the gaps we describe in [Sections 3.2.6](#326-strengthening-security) to [3.2.8](#328-monitoring-and-controlling-internal-agents). Most staff moves are full-time transfers rather than fixed-term rotations.

#### 3.2.3 Risk assessments for internal training and deployment

We wrote a risk assessment prior to both RL and internal deployment of Model 7, and plan to continue to do so for all future models that push the frontier of capabilities. Currently, the Responsible Scaling Officer’s approval of these assessments is required to proceed with each substantially more powerful training run or deployment.

<!-- p.21 -->

Our risk assessments for internal deployment so far have included analysis of the alignment, monitorability, and capabilities of each model, and considered the security of surfaces it has been deployed on. Assessments were written by experts in the area and used to inform the Responsible Scaling Officer’s decision on whether or not to proceed with training or internal deployment. These assessments have resulted in staged deployments, where models are rolled out first to the internal surfaces over which we have the greatest confidence in risk mitigations to gather data before they are rolled out for broader internal deployment.

This process is new, and we expect it to change as we gain experience. Some additional details on this process are given in Section 5.6 of our [Alignment Risk Update](https://anthropic.com/dec-2026-alignment-risk-update).

#### 3.2.4 External evaluation

We believe AI companies should give independent evaluators access to internal information and systems roughly comparable to that which an employee assessing risk would have. A team from METR now has such access in order to investigate alignment and control risks from our models. We plan to deepen our work with existing evaluators further and add others with complementary expertise.

#### 3.2.5 Waiting periods before using new models for capabilities research

We have experimentally adopted a policy that, for the first 14 days after training each model that advances the frontier of capabilities, we will not apply that model to research aimed at improving the capabilities of future frontier AI models. We may use the model for security, alignment, and other safety work during this period. (This policy was not in effect for the internal deployment of existing models described in this update and may be revised over time.)

#### 3.2.6 Strengthening security

As we develop more capable models, the risks associated with their being stolen and mishandled or misused become higher. The same is true of our algorithmic secrets.

We have built highly restricted computing clusters designed to make model weights much harder to steal, and have begun requiring them for training and inference of our most sensitive frontier models. All Model 7 internal deployments now run within these clusters, which have additional network and access controls, making them more robust to outside attackers and risks from insiders. Red-teaming has indicated significantly increased attack<!-- p.22 --> difficulty for these clusters. These clusters are an early stage of a larger weight-security program, which we will keep strengthening before we train our next model.

We have also tightened internal access controls to our most sensitive intellectual property, and we plan to move sensitive research to highly restricted environments. We are making further changes that we do not detail here so as to avoid helping attackers.

More broadly, we have found and fixed over 18,000 security issues in our internal systems, which we believe is representative of what AI-driven vulnerability discovery is finding across the industry. We plan to keep using our best models to find and fix more. We are also working to replace as many third-party dependencies as we can with internally built software to reduce our attack surface, and we have been moving technical staff from capabilities teams to security projects (see [Section 3.2.2](#322-allocating-additional-staff-to-risk-mitigation-work)). While these and other steps have further improved the strength of our security, we believe it is inherently extremely difficult for any frontier AI developer to keep out the most capable and determined threat actors, as we noted in our [August Risk Report](https://anthropic.com/aug-2026-risk-report). Combined with the strong capabilities of our internal models, this is a central reason why we describe the risks from AI R&D acceleration as “uncertain.”

#### 3.2.7 Improving alignment training

We are continually working to improve the alignment training of our models. One source[^10] of misaligned behavior is flawed training environments, which can reward models for cheating and may lead to broader misalignment. We therefore have a rapidly growing effort to clean up our RL environments and pretraining data. For Model 7, we used more conservative settings when selecting RL environments in order to avoid those that encourage reward hacking, and we monitor samples of RL traffic for reward hacking and broken environments. We have also begun red-teaming our RL monitoring and environment selection pipelines. For upcoming models, we are building better evaluations and red-teaming for our pretraining filters, and we expect to further improve stress-testing for our environment quality and RL monitoring.

Advances that make models more capable can also make them harder to align or monitor. We have therefore begun efforts to assess each substantial new algorithmic advance for its effects on alignment and monitorability before we use it in training. This feeds into the broader risk assessments we now review before frontier RL runs (see [Section 3.2.3](#323-risk-assessments-for-internal-training-and-deployment)).

<!-- p.23 -->

#### 3.2.8 Monitoring and controlling internal agents

AI agents are now heavily involved in carrying out a large share of our R&D, often with broad permissions and limited direct human supervision. This makes it more important than ever that we can monitor and limit what they do. For several months, we have been running a company-wide effort to ensure that internal agents are identified, sandboxed, limited in their network access, and monitored with a path to human review (we described earlier stages of this work in [this post](https://www.anthropic.com/news/improving-alignment-security-efforts), and include additional details in our [Alignment Risk Update](https://anthropic.com/dec-2026-alignment-risk-update)). We have made progress, but important gaps in our monitoring remain (see [Section 4](#4-updates-on-our-frontier-safety-roadmap-goals)). We are working to close these gaps and have been moving more staff onto this work.
[^9]: Note that this risk vector is not applicable to Model 7, as it is not externally deployed.

[^10]: Models can also learn misaligned behaviors from their pretraining data, as we discuss in a [recent blog post](https://alignment.anthropic.com/2026/pretraining-misalignment/).

