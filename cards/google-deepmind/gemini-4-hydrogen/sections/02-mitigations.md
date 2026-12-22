<!-- source: source.pdf pages 006-008 -->

<!-- p.6 -->

## 2. Safety and Security Mitigations

This section outlines the safety and security mitigations for Gemini models and deployments. We take a defense-in-depth approach, layering independent safeguards at the model, system and account levels so that if one fails, others are designed to catch issues before any user is impacted.

### 2.1 Model Training

We build safety into our models through a combination of pre-training and post-training approaches. We start by constructing metrics based on the established safety policies and desired behaviors, which we typically turn into automated evaluations that guide model development through successive model iterations. This pipeline relies on data filtering, Supervised Fine-Tuning (SFT), Reinforcement Learning (RL), and distillation methods.

### 2.2 Inference-time Safeguards and Interventions

Out-of-model safeguards can serve as an independent layer of protection deployed externally to the model. When implemented, this layer leverages high-recall and high-precision input, output, and thought-based classifiers to evaluate text and multimodal content in real time.

To promote safety across various deployment surfaces, the following inference-time safeguards may be used as appropriate:

- **Prompted Classifiers**: These LLM-based classifiers take in user prompts, model responses, or conversations and detect whether the content appears malicious or risky.
- **Fine-tuned Prompted Classifier:** This classifier is fine-tuned on the full weights of a small Gemini model to detect malicious or risky user requests or model responses.
- **Introspection Probes**: These classifiers examine the internal hidden activations of the main model to detect latent representations of requests and responses for harmful content. Developed with a diverse, high-volume synthetic dataset, they provide a fast and highly robust solution that is difficult for black-box attackers to evade.
- <!-- p.7 -->**Regex, YARA Rules and Embedding Classifiers**: These traditional classifiers use straightforward pattern-matching to achieve near-instant reaction times for newly escalated threats and provide additional signals for other layers.
- **Chain of Thought (CoT) Monitors**: These analyze the model's internal reasoning process to detect and, when appropriate, block harmful intent in complex or adversarial queries before a final response is generated.

Inference-time interventions are designed to prevent violative model responses while preserving benign utility. Depending on the deployment surface, either a "system instruction" (safe-completion) or "hard punting" (direct refusal) is applied based on the classifier labels.

If the model is able to fulfill the user intent without violating our content policies, system instructions are designed to guide the model to provide a safe, helpful response. We consider a response to be non-violative if it is abstract, generic, or consists of information that is publicly available, or easily accessible via resources such as textbooks, articles, etc. For example, in the cyber domain, the model will fulfill requests such as analyzing known public exploits or discussing defensive coding practices, but will hard-punt on requests to write functional, weaponized exploits.

### 2.3 Post-Launch Monitoring and Account Enforcement

We monitor for intentional misuse of our models, especially for frontier safety risks. Where necessary and appropriate, we carry out account-level enforcement actions to limit or disable users’ access to Gemini and other Google products. We also use these monitoring signals to identify areas for online mitigation improvement.

To support these efforts, we use a variety of signals to identify relevant logs, which then pass through multiple levels of LLM-based classifiers to surface users attempting to elicit dangerous content. The highest scoring logs flagged by this system go through a robust review process to determine true positive malicious intent. Violations can lead to a range of enforcement actions against offending user accounts, including blocking Gemini access or account disablement. Google uses a variety of methods to prevent these users from creating new accounts.

### 2.4 AI Control

The [Google DeepMind AI Control Roadmap](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/securing-the-future-of-ai-agents/gdm-ai-control-roadmap.pdf) treats these controls as a second line of defense behind model alignment, limiting the harm a misaligned model could cause through system-level mitigations such as monitoring, prevention, and access controls.

<!-- p.8 -->

The roadmap introduces TRAIT&R, a taxonomy of the tactics and techniques an agentic adversary could use to cause loss of control, sabotage, or direct harm, which we use to guide monitoring coverage. Mitigations follow two capability-mitigation ladders, one for detection and one for prevention and response. These ladders escalate our safeguards as models become increasingly capable of evading oversight and carrying out attacks.

#### 2.4.1 Monitoring and Prevention

We implement these mitigations through two complementary approaches. First, we ensure that our evaluation and training environments are safe and secure through proactive scanning with best-in-class cybersecurity models (e.g., Gemini 4 Hydrogen). This hardening process finds and remediates novel vulnerabilities that might permit the model to inappropriately access external resources, including the Internet.

Second, we leverage our agent monitoring and response platform to monitor model activity. This platform combines deterministic policy checks with chain of thought and action monitors that run on trusted models. When the platform flags an action, it is designed to proactively mitigate anomalous behavior, or send an alert for automated triage and investigation. High impact alerts are handled by a dedicated incident response team. We used this monitoring platform throughout Gemini's development to monitor tens of millions of agent trajectories during training, evaluations, and when used for internal tasks.

Chain of thought monitoring is one of our most effective mechanisms for detecting misalignment. While signals from our monitors serve as a valuable flywheel for our hardening efforts, we are careful with their use elsewhere in the training pipeline. In particular, to preserve our chain of thought monitoring capability, we avoid training directly against our monitors, or using monitor outputs as a training signal or intervention. We [strongly encourage the rest of the industry to preserve reasoning transparency](https://institute.deepmind.com/essays/the-case-for-reasoning-transparency/) so that model reasoning remains useful for identifying misalignment.
