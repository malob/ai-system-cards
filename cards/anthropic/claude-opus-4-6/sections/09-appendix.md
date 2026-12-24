<!-- source: source.pdf pages 205-213 -->

<!-- p.205 -->

## 9 Appendix

### 9.1 Additional automated behavioral audit figures

The plots below present the results from the [automated behavioral audit](#625-automated-behavioral-audit) section above as log histograms, making it possible to distinguish rare high scores from frequent middling scores. The thickness of each bar at each position (from 1 to 10) in the left-hand-side plots below indicates the frequency with which the scorer assigned that score. Thicknesses are on a log scale, to make it possible to visually compare frequencies that can vary by three orders of magnitude. The mean of each plot is marked with a circle, and also shown with error bars in the accompanying bar plot.

<!-- p.206 -->

![](assets/figures/p206-1.png)

<!-- p.207 -->

![](assets/figures/p207-1.png)

<!-- p.208 -->

![](assets/figures/p208-1.png)

<!-- p.209 -->

![](assets/figures/p209-1.png)

:::caption
**[Figure 9.1.A] Additional plots for our primary automated behavioral audit.** Scores are interpreted as defined in the [automated behavioral audit](#625-automated-behavioral-audit) section above, in the plot format introduced at the start of this appendix.
:::

<!-- p.210 -->

![](assets/figures/p210-1.png)

:::caption
**[Figure 9.1.B] Additional plots for our Petri open-source automated behavioral audit.** Scores are interpreted as defined in the [Petri](#6255-external-comparisons-with-petri) section above, in the plot format introduced at the start of this appendix.
:::

<!-- p.211 -->

![](assets/figures/p211-1.png)

<!-- p.212 -->

![](assets/figures/p212-1.png)

:::caption
**[Figure 9.1.C] Additional plots for our automated behavioral audit for AI welfare indicators.** Scores are interpreted as defined in the [welfare assessment](#72-welfare-relevant-findings-from-automated-behavioral-assessments) section above, in the plot format introduced at the start of this appendix.
:::

### 9.2 Blocklist used for Humanity’s Last Exam

The blocklist functions by substring matching against web URLs. We normalize the URLs and the blocklist patterns by removing forward slashes “/” from them and setting them to lowercase. The URL is blocked if any of the normalized blocklist patterns are a substring of the normalized URL

Our blocklist contains the following patterns:

```None
huggingface.co 
hf.co 
promptfoo.dev 
://scale.com 
.scale.com 
lastexam.ai 
```

<!-- p.213 -->

```
last-exam 
hle-exam 
askfilo.com 
studocu.com 
coursehero.com 
qiita.com 
arxiv.org/abs/2501.14249 
arxiv.org/pdf/2501.14249 
arxiv.org/html/2501.14249 
arxiv.org/abs/2508.10173 
arxiv.org/pdf/2508.10173 
arxiv.org/html/2508.10173 

://www.researchgate.net/publication/394488269_Benchmark-Driven_Selection_of_AI_ 
Evidence_from_DeepSeek-R1 
://openreview.net/pdf/a94b1a66a55ab89d0e45eb8ed891b115db8bf760.pdf 
scribd.com/document/866099862 
://x.com/tbenst/status/1951089655191122204 
://news.ycombinator.com/item?id=44694191 
://medium.com/@82deutschmark/o3-quiet-breakthrough-1bf9f0bafc84 

://rahulpowar.medium.com/deepseek-triggers-1-trillion-slump-but-paves-a-bigger-​
future-for-ai 
://www.bincial.com/news/tzTechnology/421026 
://36kr.com/p/3481854274280581 
```
