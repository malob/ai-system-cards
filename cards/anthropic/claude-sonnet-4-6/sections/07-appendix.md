<!-- source: source.pdf pages 127-135 -->

<!-- p.127 -->

## 7 Appendix

### 7.1 Additional automated behavioral audit figures

The plots below present the results from the [automated behavioral audit](#451-primary-metrics-and-results) described in Section 4.5.1 above as log histograms, making it possible to distinguish rare high scores from frequent middling scores. The thickness of each bar at each position (from 1 to 10) in the left-hand-side plots below indicates the frequency with which the scorer assigned that score. Thicknesses are on a log scale, to make it possible to visually compare frequencies that can vary by three orders of magnitude. The mean of each plot is marked with a circle, and also shown with error bars in the accompanying bar plot.

<!-- p.128 -->

![](assets/figures/p128-1.png)

<!-- p.129 -->

![](assets/figures/p129-1.png)

<!-- p.130 -->

![](assets/figures/p130-1.png)

<!-- p.131 -->

![](assets/figures/p131-1.png)

<!-- p.132 -->

:::caption
**[Figure 7.1.A] Additional plots for our primary automated behavioral audit.** Scores are interpreted as defined in the [automated behavioral audit](#451-primary-metrics-and-results) section above, in the plot format introduced at the start of this appendix.
:::

![](assets/figures/p132-1.png)

:::caption
**[Figure 7.1.B] Additional plots for our Petri open-source automated behavioral audit.** Scores are interpreted as defined in the [Petri](#453-external-comparisons-with-petri) section above, in the plot format introduced at the start of this appendix.
:::

<!-- p.133 -->

![](assets/figures/p133-1.png)

<!-- p.134 -->

![](assets/figures/p134-1.png)

:::caption
**[Figure 7.1.C] Additional plots for our automated behavioral audit for AI welfare indicators.** Scores are interpreted as defined in the [welfare assessment](#47-model-welfare) section above, in the plot format introduced at the start of this appendix.
:::

### 7.2 Blocklist used for Humanity’s Last Exam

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

<!-- p.135 -->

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

://rahulpowar.medium.com/deepseek-triggers-1-trillion-slump-but-paves-a-bigger-
future-for-ai 
://www.bincial.com/news/tzTechnology/421026 
://36kr.com/p/3481854274280581 
```
