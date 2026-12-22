# Links between archived documents — inventory

Generated 2026-12-22 by `node site/scripts/archive-link-inventory.mjs --check-live` over the canonical sections (no re-pointing).

**218** links name a document the archive hosts (93 canonical-url, 19 source-url, 70 exact-bytes, 36 prior-revision); 4 open a page marker. 161 further links name documents the archive does not host. Page "fn" = a link inside a footnote definition.

## Archive identities

| card | SHA-1 (CDN path key) | canonical pointers | earlier prints |
| --- | --- | --- | --- |
| anthropic/claude-opus-5-6 | `7996e9381a20…` | https://anthropic.com/claude-opus-5-6-sonnet-5-6-system-card | — |
| google-deepmind/gemini-4-carbon | `c9f5cf98942e…` | source: https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf | — |
| anthropic/claude-fable-5-2 | `27d60918d218…` | https://anthropic.com/claude-fable-5-2-mythos-5-2-system-card | — |
| google-deepmind/gemini-4-argon | `bc63c1f3da19…` | source: https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf | — |
| anthropic/claude-opus-5-5 | `fc1b44717c85…` | https://anthropic.com/claude-opus-5-5-system-card | — |
| anthropic/claude-fable-5-1 | `0339e6a7c5c7…` | https://anthropic.com/claude-fable-5-1-mythos-5-1-system-card | — |
| anthropic/risk-report-2026-08 | `f61d49fa5596…` | https://anthropic.com/aug-2026-risk-report | — |
| anthropic/claude-opus-5 | `ceaf5c7ff278…` | https://anthropic.com/claude-opus-5-system-card | `c5fbac3f…` July 24, 2026 first print; `b514064a…` July 24, 2026 reprint |
| anthropic/claude-fable-5 | `57a52ea7d8f0…` | https://anthropic.com/claude-fable-5-mythos-5-system-card<br>https://anthropic.com/claude-mythos-5-system-card | `d00db56f…` June 9, 2026 first print; `2f9323ab…` June 11, 2026 revision |

## Citing card → cited card

| citing card | cited card | links | identified by |
| --- | --- | ---: | --- |
| anthropic/claude-fable-5-1 | anthropic/claude-fable-5 | 5 | prior-revision 3, canonical-url 2 |
| anthropic/claude-fable-5-1 | anthropic/claude-opus-5 | 17 | prior-revision 16, canonical-url 1 |
| anthropic/claude-fable-5-1 | anthropic/risk-report-2026-08 | 10 | exact-bytes 3, canonical-url 7 |
| anthropic/claude-fable-5-2 | anthropic/claude-fable-5 | 2 | exact-bytes 2 |
| anthropic/claude-fable-5-2 | anthropic/claude-fable-5-1 | 13 | exact-bytes 13 |
| anthropic/claude-fable-5-2 | anthropic/claude-opus-5 | 2 | prior-revision 2 |
| anthropic/claude-fable-5-2 | anthropic/claude-opus-5-5 | 35 | exact-bytes 24, canonical-url 11 |
| anthropic/claude-fable-5-2 | anthropic/risk-report-2026-08 | 11 | exact-bytes 3, canonical-url 8 |
| anthropic/claude-opus-5 | anthropic/claude-fable-5 | 6 | prior-revision 3, canonical-url 3 |
| anthropic/claude-opus-5-5 | anthropic/claude-fable-5 | 1 | exact-bytes 1 |
| anthropic/claude-opus-5-5 | anthropic/claude-fable-5-1 | 23 | exact-bytes 22, canonical-url 1 |
| anthropic/claude-opus-5-5 | anthropic/claude-opus-5 | 3 | prior-revision 3 |
| anthropic/claude-opus-5-5 | anthropic/risk-report-2026-08 | 11 | canonical-url 11 |
| anthropic/claude-opus-5-6 | anthropic/claude-fable-5-1 | 3 | canonical-url 3 |
| anthropic/claude-opus-5-6 | anthropic/claude-fable-5-2 | 19 | canonical-url 19 |
| anthropic/claude-opus-5-6 | anthropic/claude-opus-5 | 1 | canonical-url 1 |
| anthropic/claude-opus-5-6 | anthropic/claude-opus-5-5 | 7 | canonical-url 7 |
| anthropic/claude-opus-5-6 | anthropic/risk-report-2026-08 | 8 | canonical-url 8 |
| anthropic/risk-report-2026-08 | anthropic/claude-fable-5 | 20 | prior-revision 9, canonical-url 9, exact-bytes 2 |
| anthropic/risk-report-2026-08 | anthropic/claude-opus-5 | 2 | canonical-url 2 |
| google-deepmind/gemini-4-carbon | google-deepmind/gemini-4-argon | 19 | source-url 19 |

## Page-anchored links

| citing card | source page | link text | original | archive page |
| --- | ---: | --- | --- | --- |
| google-deepmind/gemini-4-carbon | 82 | Section 6.1 of the Gemini 4 Argon Safety & Security Report. | `https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf#page=203` | google-deepmind/gemini-4-argon #p-203 |
| anthropic/claude-fable-5-2 | 83 | Claude Opus 5.5 System Card | `https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf#page=83.26` | anthropic/claude-opus-5-5 #p-83 |
| anthropic/claude-fable-5-2 | 225 | Claude Opus 5.5 System Card | `https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf#page=83.26` | anthropic/claude-opus-5-5 #p-83 |
| anthropic/claude-fable-5-2 | 241 | Claude Opus 5.5 System Card | `https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf#page=83.26` | anthropic/claude-opus-5-5 #p-83 |

## Live check

| card | check | URL | result |
| --- | --- | --- | --- |
| anthropic/claude-opus-5-6 | source URL | `https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf` | ok (HTTP 200, serves `7996e938…`) |
| anthropic/claude-opus-5-6 | canonical pointer | `https://anthropic.com/claude-opus-5-6-sonnet-5-6-system-card` | ok (HTTP 200, serves `7996e938…`) |
| anthropic/claude-opus-5-6 | canonical pointer | `https://anthropic.com/document/claude-opus-5-6-sonnet-5-6-system-card` | ok (HTTP 200, serves `7996e938…`) |
| google-deepmind/gemini-4-carbon | source URL | `https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf` | ok (HTTP 200, generation 1794326790243583) |
| anthropic/claude-fable-5-2 | source URL | `https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf` | ok (HTTP 200, serves `27d60918…`) |
| anthropic/claude-fable-5-2 | canonical pointer | `https://anthropic.com/claude-fable-5-2-mythos-5-2-system-card` | ok (HTTP 200, serves `27d60918…`) |
| anthropic/claude-fable-5-2 | canonical pointer | `https://anthropic.com/document/claude-fable-5-2-mythos-5-2-system-card` | ok (HTTP 200, serves `27d60918…`) |
| google-deepmind/gemini-4-argon | source URL | `https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf` | drift, excused: 2026-10-20 re-upload not yet re-onboarded (docs/state.md queue) (HTTP 200, generation 1792503303995793) |
| anthropic/claude-opus-5-5 | source URL | `https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf` | ok (HTTP 200, serves `fc1b4471…`) |
| anthropic/claude-opus-5-5 | canonical pointer | `https://anthropic.com/claude-opus-5-5-system-card` | ok (HTTP 200, serves `fc1b4471…`) |
| anthropic/claude-opus-5-5 | canonical pointer | `https://anthropic.com/document/claude-opus-5-5-system-card` | ok (HTTP 200, serves `fc1b4471…`) |
| anthropic/claude-fable-5-1 | source URL | `https://www-cdn.anthropic.com/0339e6a7c5c7b87f5c07798616dc32c215d14235/Claude%20Fable%205.1%20&%20Claude%20Mythos%205.1%20System%20Card.pdf` | ok (HTTP 200, serves `0339e6a7…`) |
| anthropic/claude-fable-5-1 | canonical pointer | `https://anthropic.com/claude-fable-5-1-mythos-5-1-system-card` | ok (HTTP 200, serves `0339e6a7…`) |
| anthropic/claude-fable-5-1 | canonical pointer | `https://anthropic.com/document/claude-fable-5-1-mythos-5-1-system-card` | ok (HTTP 200, serves `0339e6a7…`) |
| anthropic/risk-report-2026-08 | source URL | `https://www-cdn.anthropic.com/f61d49fa5596956a5dec75fea0e973bf6a6a8378/Redacted%20Risk%20Report%20August%202026%20.pdf` | ok (HTTP 200, serves `f61d49fa…`) |
| anthropic/risk-report-2026-08 | canonical pointer | `https://anthropic.com/aug-2026-risk-report` | ok (HTTP 200, serves `f61d49fa…`) |
| anthropic/risk-report-2026-08 | canonical pointer | `https://anthropic.com/document/aug-2026-risk-report` | ok (HTTP 200, serves `f61d49fa…`) |
| anthropic/claude-opus-5 | source URL | `https://www-cdn.anthropic.com/ceaf5c7ff2783855203fde8208ec311252dced5b/Claude%20Opus%205%20System%20Card.pdf` | ok (HTTP 200, serves `ceaf5c7f…`) |
| anthropic/claude-opus-5 | canonical pointer | `https://anthropic.com/claude-opus-5-system-card` | ok (HTTP 200, serves `ceaf5c7f…`) |
| anthropic/claude-opus-5 | canonical pointer | `https://anthropic.com/document/claude-opus-5-system-card` | ok (HTTP 200, serves `ceaf5c7f…`) |
| anthropic/claude-opus-5 | earlier print (July 24, 2026 first print) | `https://assets.claude.com/c5fbac3f0b1280a933ebd26d3cb8bb9f5bdeaf48.pdf` | ok (HTTP 200, serves `c5fbac3f…`) |
| anthropic/claude-opus-5 | earlier print (July 24, 2026 reprint) | `https://assets.claude.com/b514064af1408018e64b1ad24e7d5e75850b4ffd.pdf` | ok (HTTP 200, serves `b514064a…`) |
| anthropic/claude-fable-5 | source URL | `https://www-cdn.anthropic.com/57a52ea7d8f0e54e8a542e908266086df425cdf5/Claude%20Fable%205%20&%20Claude%20Mythos%205%20System%20Card.pdf` | ok (HTTP 200, serves `57a52ea7…`) |
| anthropic/claude-fable-5 | canonical pointer | `https://anthropic.com/claude-fable-5-mythos-5-system-card` | ok (HTTP 200, serves `57a52ea7…`) |
| anthropic/claude-fable-5 | canonical pointer | `https://anthropic.com/document/claude-fable-5-mythos-5-system-card` | ok (HTTP 200, serves `57a52ea7…`) |
| anthropic/claude-fable-5 | canonical pointer | `https://anthropic.com/claude-mythos-5-system-card` | ok (HTTP 200, serves `57a52ea7…`) |
| anthropic/claude-fable-5 | canonical pointer | `https://anthropic.com/document/claude-mythos-5-system-card` | ok (HTTP 200, serves `57a52ea7…`) |
| anthropic/claude-fable-5 | earlier print (June 9, 2026 first print) | `https://assets.claude.com/d00db56fa754a1b115b6dd7cb2e3c342ee809620.pdf` | ok (HTTP 200, serves `d00db56f…`) |
| anthropic/claude-fable-5 | earlier print (June 11, 2026 revision) | `https://assets.claude.com/2f9323abbcc4abe219577539efe19a623c9ca2bd.pdf` | ok (HTTP 200, serves `2f9323ab…`) |
| anthropic/risk-report-2026-08 | cited form (canonical-url) | `https://www.anthropic.com/aug-2026-risk-report` | ok (HTTP 200, serves `f61d49fa…`) |
| anthropic/claude-fable-5-1 | cited form (canonical-url) | `https://www.anthropic.com/claude-fable-5-1-mythos-5-1-system-card` | ok (HTTP 200, serves `0339e6a7…`) |
| anthropic/claude-fable-5-2 | cited form (canonical-url) | `https://www.anthropic.com/claude-fable-5-2-mythos-5-2-system-card` | ok (HTTP 200, serves `27d60918…`) |
| anthropic/claude-opus-5 | cited form (canonical-url) | `https://www.anthropic.com/claude-opus-5-system-card` | ok (HTTP 200, serves `ceaf5c7f…`) |
| anthropic/claude-opus-5-5 | cited form (canonical-url) | `https://www.anthropic.com/claude-opus-5-5-system-card` | ok (HTTP 200, serves `fc1b4471…`) |
| anthropic/claude-opus-5-5 | cited form (canonical-url) | `https://www.anthropic.com/document/claude-opus-5-5-system-card` | ok (HTTP 200, serves `fc1b4471…`) |
| anthropic/risk-report-2026-08 | cited form (exact-bytes) | `https://assets.claude.com/f61d49fa5596956a5dec75fea0e973bf6a6a8378.pdf` | ok (HTTP 200, serves `f61d49fa…`) |
| anthropic/claude-opus-5 | cited form (prior-revision) | `https://www-cdn.anthropic.com/b514064af1408018e64b1ad24e7d5e75850b4ffd/Claude%20Opus%205%20System%20Card.pdf` | ok (HTTP 200, serves `b514064a…`) |
| anthropic/claude-fable-5 | cited form (prior-revision) | `https://www-cdn.anthropic.com/d00db56fa754a1b115b6dd7cb2e3c342ee809620.pdf` | ok (HTTP 200, serves `d00db56f…`) |
| anthropic/claude-opus-5 | cited form (canonical-url) | `http://anthropic.com/claude-opus-5-system-card` | ok (HTTP 200, serves `ceaf5c7f…`) |
| anthropic/claude-fable-5 | cited form (canonical-url) | `http://anthropic.com/claude-mythos-5-system-card` | ok (HTTP 200, serves `57a52ea7…`) |
| anthropic/claude-fable-5 | cited form (prior-revision) | `https://www-cdn.anthropic.com/2f9323abbcc4abe219577539efe19a623c9ca2bd/Claude%20Fable%205%20&%20Claude%20Mythos%205%20System%20Card.pdf` | ok (HTTP 200, serves `2f9323ab…`) |

## Document links the archive does not host

Every unresolved link to a PDF, a publisher-CDN file or a document-like anthropic.com pointer, grouped by print (CDN hash) or URL. A print is matched by its hash alone, so these start opening the archive automatically when a card with those bytes is added; a pointer or another URL form needs the new card to declare it.

| links | print or URL | link text (sample) | citing cards | serves |
| ---: | --- | --- | --- | --- |
| 18 | `anthropic.com/claude-mythos-preview-risk-report` | Claude Mythos Preview Alignment Risk Update / Claude Mythos Preview Alignment Risk Update. | anthropic/claude-fable-5-1, anthropic/claude-opus-5, anthropic/claude-fable-5 | `3edfc1a7…` |
| 17 | `print 0bacdc8440ea96e62a8766d99ebe1d4eea6d5f3a` | Responsible Scaling Policy / RSP | anthropic/claude-opus-5-6, anthropic/claude-fable-5-2, anthropic/claude-opus-5-5, anthropic/claude-fable-5-1, anthropic/risk-report-2026-08 |  |
| 14 | `print 08ab9158070959f88f296514c21b7facce6f52bc` | Claude / Mythos Preview System Card | anthropic/claude-fable-5-2, anthropic/claude-opus-5-5, anthropic/claude-fable-5-1, anthropic/risk-report-2026-08, anthropic/claude-opus-5, anthropic/claude-fable-5 |  |
| 12 | `anthropic.com/claude-mythos-preview-system-card` | Claude Mythos Preview System Card / Mythos Preview System Card | anthropic/claude-opus-5-6, anthropic/risk-report-2026-08, anthropic/claude-fable-5 | `76248164…` |
| 10 | `anthropic.com/feb-2026-risk-report` | previous Risk Report / our previous Risk Report | anthropic/risk-report-2026-08, anthropic/claude-opus-5, anthropic/claude-fable-5 | `f4294ebe…` |
| 8 | `print 037f06850df7fbe871e206dad004c3db5fd50340` | Claude Opus 4.7 System Card | anthropic/claude-fable-5-2, anthropic/claude-opus-5-5, anthropic/claude-fable-5-1, anthropic/claude-opus-5, anthropic/claude-fable-5 |  |
| 7 | `anthropic.com/dec-2026-aird-risk-update` | December 2026 AI R&D Risk Update | anthropic/claude-opus-5-6 | `5138206b…` |
| 6 | `print 14e4fb01875d2a69f646fa5e574dea2b1c0ff7b5` | Claude Opus 4.6 System Card / Section 8.3 | anthropic/claude-fable-5-2, anthropic/claude-opus-5-5, anthropic/claude-opus-5, anthropic/claude-fable-5 |  |
| 5 | `anthropic.com/claude-opus-4-8-system-card` | Claude Opus 4.8 / Claude Opus 4.8 System Card | anthropic/risk-report-2026-08, anthropic/claude-fable-5 | `0f0c97ad…` |
| 5 | `print 0b4915911bb0d19eca5b5ee635c80fef830a37ea` | its system card / Claude Opus 4.8 System Card | anthropic/claude-fable-5-1, anthropic/claude-fable-5 |  |
| 5 | `print 870c8f525702625d2c62fc6dd04c857e3250bec1` | Claude Sonnet 5.5 / Sonnet 5.5 | anthropic/claude-fable-5-2 |  |
| 5 | `storage.googleapis.com/deepmind-media/gemini/gemini_3-7_flash_fsf_report.pdf` | Frontier Safety Report for Gemini 3.7 Flash / Gemini 3.7 Flash Frontier Safety Report | google-deepmind/gemini-4-argon |  |
| 4 | `anthropic.com/dec-2026-alignment-risk-update` | December 2026 Alignment Risk Update | anthropic/claude-opus-5-6 | `b0793686…` |
| 4 | `print 79c2d46d997783b9d2fb3241de43218158e5f25c` | Mythos Preview Alignment Risk Update / Section 5.5.1 | anthropic/risk-report-2026-08, anthropic/claude-opus-5, anthropic/claude-fable-5 |  |
| 4 | `print c11e84981d0a7281a1b229f3fa6af0da66eaf43f` | Responsible Scaling Policy / RSP | anthropic/claude-opus-5, anthropic/claude-fable-5 |  |
| 3 | `anthropic.com/claude-opus-4-6-system-card` | Claude Opus 4.6 System Card | anthropic/claude-fable-5-1, anthropic/risk-report-2026-08, anthropic/claude-fable-5 | `6a5fa276…` |
| 3 | `print 097c63b5fe7dd8b14866e1f15bb1910ec713658a` | previous Risk Report / Risk Report | anthropic/risk-report-2026-08, anthropic/claude-opus-5, anthropic/claude-fable-5 |  |
| 3 | `print e1080d6bf5ae2018ea3c2f414064be03232f5be5` | Claude Haiku 5.5 System Card | anthropic/claude-fable-5-2 |  |
| 2 | `anthropic.com/claude-haiku-5-5-system-card` | Claude Haiku 5.5 System Card | anthropic/claude-opus-5-6 | `e1080d6b…` |
| 2 | `anthropic.com/claude-opus-4-7-system-card` | Claude Opus 4.7 System Card | anthropic/claude-opus-5-6, anthropic/claude-fable-5 | `037f0685…` |
| 2 | `print 283ef97c476cf442c91d9a37d5b214242a55bb92` | Claude Sonnet 5 System Card | anthropic/claude-opus-5 |  |
| 2 | `storage.googleapis.com/deepmind-media/DeepMind.com/Blog/securing-the-future-of-ai-agents/gdm-ai-control-roadmap.pdf` | Google DeepMind AI Control Roadmap | google-deepmind/gemini-4-carbon, google-deepmind/gemini-4-argon |  |
| 1 | `anthropic.com/claude-4-system-card` | Claude Opus 4 System Card | anthropic/risk-report-2026-08 | `6d8a8055…` |
| 1 | `anthropic.com/claude-sonnet-5-system-card` | Claude Sonnet 5 System Card | anthropic/risk-report-2026-08 | `283ef97c…` |
| 1 | `assets.anthropic.com/m/99128ddd009bdcb/Claude-Haiku-4-5-System-Card.pdf` | Claude Haiku 4.5 System Card | anthropic/risk-report-2026-08 |  |
| 1 | `cdn.openai.com/pdf/df438d70-e3fe-4a6c-a403-ff632def8f79/disrupting-malicious-uses-of-ai.pdf` | Disrupting malicious uses of our models: an update | google-deepmind/gemini-4-argon |  |
| 1 | `deploymentsafety.openai.com/gpt-6-astra/gpt-6-astra.pdf` | OpenAI, 2026 | google-deepmind/gemini-4-argon |  |
| 1 | `nissenbaum.tech.cornell.edu/papers/H. Nissenbaum%2C _Privacy as Contextual Integrity.pdf` | Nissenbaum, 2004 | google-deepmind/gemini-4-argon |  |
| 1 | `print 0a58d567024a8b448ff15158ebc3625328dfcc1f` | Advanced AI Framework | anthropic/claude-opus-5-6 |  |
| 1 | `print 0f0c97ad20d8005706296bd92aa1c27c6b2f4f61` | Claude Opus 4.8 System Card | anthropic/claude-opus-5 |  |
| 1 | `print 7624816413e9b4d2e3ba620c5a5e091b98b190a5` | system card for Claude Mythos Preview | anthropic/claude-fable-5-1 |  |
| 1 | `print 872c653b2d0501d6ab44cf87f43e1dc4853e4d37` | Responsible Scaling Policy | anthropic/claude-fable-5 |  |
| 1 | `print 8b8380204f74670be75e81c820ca8dda846ab289` | Claude Mythos Preview System Card | anthropic/claude-fable-5 |  |
| 1 | `print 9e6a1044980d8c4ed85669faf9c2a8342e2e9f1e` | Claude Sonnet 5 System Card | anthropic/claude-opus-5 |  |
| 1 | `print 9ea607a5dd67c168093829b701f3a0a6d21156d5` | Economic Policy Framework | anthropic/risk-report-2026-08 |  |
| 1 | `print c886650a2e96fc0925c805a1a7ca77314ccbf4a6` | Claude Opus 4.8 System Card | anthropic/claude-fable-5 |  |
| 1 | `print e50be2e51e7695dc4b1366a37a245a597377d3b5` | Detecting and countering misuse of AI: September 2026 | google-deepmind/gemini-4-argon |  |
| 1 | `storage.googleapis.com/deepmind-media/gemini-robotics/Gemini-Robotics-2-Safety.pdf` | ASIMOV-Agentic | google-deepmind/gemini-4-argon |  |
| 1 | `storage.googleapis.com/deepmind-media/Model-Cards/Gemini-4-Argon-Model-Card.pdf` | Gemini 4 Model Card | google-deepmind/gemini-4-argon |  |
| 1 | `storage.googleapis.com/deepmind-media/Model-Cards/Gemini-4-Carbon-Model-Card.pdf` | Gemini 4 Carbon Model Card | google-deepmind/gemini-4-carbon |  |
| 1 | `www.nber.org/system/files/working_papers/w30565/w30565.pdf` | Glennerster, Snyder, and Tan 2023 | anthropic/risk-report-2026-08 |  |
| 1 | `www.state.gov/wp-content/uploads/2025/04/2025-Arms-Control-Treaty-Compliance-Report_Final-Accessible.pdf` | https://www.state.gov/wp-content/uploads/2025/04/2025-Arms-Control-Treaty-Compliance-Report_Final-Accessible.pdf | anthropic/risk-report-2026-08 |  |

## Every hosted-document link

| citing card | page | link text | identified by | target |
| --- | ---: | --- | --- | --- |
| anthropic/claude-opus-5-6 | 2 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 15 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 20 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | canonical-url | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-6 | 20 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 22 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 23 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 31 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 31 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 32 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 33 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 35 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 36 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 46 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-6 | 61 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 63 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 75 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 81 | Claude Opus 5 System Card | canonical-url | anthropic/claude-opus-5 |
| anthropic/claude-opus-5-6 | 85 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 86 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 90 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 102 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 110 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 120 | Claude Fable 5.2 and | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 121 | Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 137 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 148 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 151 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 155 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 163 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 163 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | canonical-url | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-6 | 165 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | canonical-url | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-6 | 194 | our recent assessment | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 219 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 229 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 235 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-opus-5-6 | 240 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 255 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| anthropic/claude-opus-5-6 | 270 | Claude Fable 5.2 and Claude Mythos 5.2 System Card | canonical-url | anthropic/claude-fable-5-2 |
| google-deepmind/gemini-4-carbon | 15 | safety arguments | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 15 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 18 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 20 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 30 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 30 | Gemini 4 Argon report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 31 | Gemini 4 Argon report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 31 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 31 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 39 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 41 | Gemini 4 Argon report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 42 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 42 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 43 | Gemini 4 Argon report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 44 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 45 | Gemini 4 Argon Safety and Security Report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 46 | Gemini 4 Argon report | source-url | google-deepmind/gemini-4-argon |
| google-deepmind/gemini-4-carbon | 82 | Section 6.1 of the Gemini 4 Argon Safety & Security Report. | source-url | google-deepmind/gemini-4-argon #p-203 |
| google-deepmind/gemini-4-carbon | 82 | Gemini 4 Argon | source-url | google-deepmind/gemini-4-argon |
| anthropic/claude-fable-5-2 | 2 | August 2026 Risk Report | exact-bytes | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 13 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 14 | Risk Report | exact-bytes | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 16 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 23 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 31 | Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 32 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 33 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 35 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 35 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 36 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 36 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 36 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 38 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 39 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 43 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 45 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 56 | Claude Fable 5.1 | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 56 | Claude Opus 5.5 | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 57 | Claude Opus 5.5 | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 57 | Claude Fable 5.1 and Claude Mythos 5.1 | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 70 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 75 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-2 | 81 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-2 | 83 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 83 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 #p-83 |
| anthropic/claude-fable-5-2 | 84 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 84 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 86 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 91 | August 2026 Risk Report | exact-bytes | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 91 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 98 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 98 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 100 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 101 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 101 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-2 | 103 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 121 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 122 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 130 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 138 | previous system cards | exact-bytes | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-2 | 145 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 147 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 149 | Claude Opus 5.5 | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 149 | Claude Fable 5.1 and Claude Mythos 5.1 | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 155 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 156 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 156 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 158 | previous system cards | exact-bytes | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-2 | 158 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 158 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 159 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 161 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 161 | Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 175 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-2 | 185 | Claude Opus 5.5 | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 185 | that system card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 213 | Opus 5.5 | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 225 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 #p-83 |
| anthropic/claude-fable-5-2 | 226 | Claude Opus 5.5 System Card | canonical-url | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 241 | Claude Opus 5.5 System Card | exact-bytes | anthropic/claude-opus-5-5 #p-83 |
| anthropic/claude-fable-5-2 | 249 | Opus 5.5 | exact-bytes | anthropic/claude-opus-5-5 |
| anthropic/claude-fable-5-2 | 249 | Fable 5.1 | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 2 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 12 | August Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 14 | Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 15 | is available here | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 15 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 17 | Claude Fable 5.1 & Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 33 | Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 34 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 36 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 36 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 38 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 45 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 59 | Claude Fable 5.1 and Claude Mythos 5.1 | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 61 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 62 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 65 | prior models | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 72 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 77 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-opus-5-5 | 79 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 80 | Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 81 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-opus-5-5 | 84 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 85 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 86 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 87 | Claude Fable 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 94 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 100 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 102 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-opus-5-5 | 133 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 136 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 141 | previous system cards | exact-bytes | anthropic/claude-fable-5 |
| anthropic/claude-opus-5-5 | 141 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 144 | Claude Fable 5.1 and Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 144 | Claude Fable 5.1 and Mythos 5.1 System Card | canonical-url | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 148 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 174 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-opus-5-5 | 205 | Claude Fable 5.1 and Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-opus-5-5 | 219 | Claude Mythos 5.1 System Card | exact-bytes | anthropic/claude-fable-5-1 |
| anthropic/claude-fable-5-1 | 2 | August 2026 Risk Report | exact-bytes | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 14 | Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 15 | is available here | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 15 | Risk Report | exact-bytes | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 16 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 17 | Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-1 | 34 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 34 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-1 | 34 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 36 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 38 | our most recent Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 42 | August 2026 Risk Report | canonical-url | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 57 | Claude Opus 5 | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 57 | Claude Fable 5 | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-1 | 59 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 64 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 70 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 75 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 78 | Claude Opus 5’s System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 79 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 82 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 94 | August 2026 Risk Report | exact-bytes | anthropic/risk-report-2026-08 |
| anthropic/claude-fable-5-1 | 127 | Claude Opus 5 system card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 131 | Claude Fable 5 and Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-1 | 135 | Claude Fable 5 and Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/claude-fable-5-1 | 164 | Claude Opus 5 System Card | canonical-url | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 168 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 189 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 194 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 203 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 203 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/claude-fable-5-1 | 204 | Claude Opus 5 System Card | prior-revision (July 24, 2026 reprint) | anthropic/claude-opus-5 |
| anthropic/risk-report-2026-08 | 16 | its System Card | canonical-url | anthropic/claude-opus-5 |
| anthropic/risk-report-2026-08 | 28 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 29 | Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 31 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 33 | Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 35 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 36 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 36 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 43 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 46 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 48 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 58 | Mythos 5 system card | exact-bytes | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 62 | that model’s System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 79 | Claude Fable 5 & Claude Mythos 5 System Card | exact-bytes | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 98 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 125 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 145 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 166 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 182 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 182 | Claude Fable 5 & Claude Mythos 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/risk-report-2026-08 | 183 | Claude Opus 5 System Card | canonical-url | anthropic/claude-opus-5 |
| anthropic/risk-report-2026-08 | fn | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/claude-opus-5 | 29 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
| anthropic/claude-opus-5 | 33 | Claude Fable 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/claude-opus-5 | 34 | Claude Fable 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/claude-opus-5 | 35 | Claude Fable 5 System Card | canonical-url | anthropic/claude-fable-5 |
| anthropic/claude-opus-5 | 116 | Claude Fable 5 & Claude Mythos 5 System Card | prior-revision (June 11, 2026 revision) | anthropic/claude-fable-5 |
| anthropic/claude-opus-5 | 153 | Claude Fable 5 System Card | prior-revision (June 9, 2026 first print) | anthropic/claude-fable-5 |
