<!-- eslint-disable vue/multi-word-component-names -->
<template>
  <div class="markdown-body">
    <h2>DeepReport Technical Paper</h2>
    <p>
      This is the official website for the paper
      <span class="title"
        >&quot;Exploring and Verbalizing Academic Ideas by Concept
        Co-occurrence&quot;</span
      >
      by Yi Xu, Shuqian Sheng, Bo Xue, Luoyi Fu, Xinbing Wang, and Chenghu Zhou.
      The paper proposes a framework based on concept co-occurrence for academic
      inspiration, which has been integrated into a research assistant system
      DeepReport. The system can assist researchers in expediting the process of
      discovering new ideas.
    </p>
    <p>
      The official repository can be accessed at
      <a href="https://github.com/xyjigsaw/Kiscovery"
        >Github</a
      >.
    </p>
    <h2 id="statistics">Statistics</h2>
    <p>
      The evolving concept co-occurrence graph and co-occurrence citation
      quintuple datasets used in this study are available for download in
      <a href="https://huggingface.co/Reacubeth">Huggingface</a>.
    </p>
    <h3 id="evolving-concept-co-occurrence-graph">
      Evolving Concept Co-occurrence Graph
    </h3>
    <p>
      To train our model for temporal link prediction, we first collect 240
      essential and common queries from 19 disciplines and one special topic
      (COVID-19). Then, we enter these queries into the paper database to fetch
      the most relevant papers between 2000 and 2021 with Elasticsearch, a
      modern text retrieval engine that stores and retrieves papers. Afterward,
      we use information extraction tools including
      <a href="https://github.com/shangjingbo1226/AutoPhrase">AutoPhrase</a> to
      identify concepts. Only high-quality concepts that appear in our database
      will be preserved. Finally, we construct 240 evolving concept
      co-occurrence graphs, each containing 22 snapshots according to the
      co-occurrence relationship. The statistics of the concept co-occurrence
      graphs are provided in Appendix I.
    </p>
    <p>
      <a href="https://huggingface.co/datasets/Reacubeth/ConceptGraph"
        >Download from Huggingface</a
      >
    </p>
    <p>Download with git, and you should install git-lfs first</p>
    <pre><code class="lang-bash">sudo apt-get <span class="hljs-keyword">install</span> git-lfs
# <span class="hljs-keyword">OR</span>
brew <span class="hljs-keyword">install</span> git-lfs

git lfs <span class="hljs-keyword">install</span>
git <span class="hljs-keyword">clone</span> https://huggingface.co/datasets/Reacubeth/ConceptGraph
</code></pre>
    <h3 id="co-occurrence-citation-quintuple">
      Co-occurrence Citation Quintuple
    </h3>
    <p>
      We construct and release a dataset of co-occurrence citation quintuples,
      which is used to train text generation model for idea verbalization. The
      process of identifying and processing concepts is similar to constructing
      the concept co-occurrence graph. Heuristic rules are adopted to filter
      redundant and noisy sentences, further improving the quality of the
      quintuples used for idea generation. More details of co-occurrence
      citation quintuples can be found in Appendix B, C, and J.
    </p>
    <p>
      <img
        src="https://github.com/xyjigsaw/Kiscovery/raw/master/Quintuple.png"
        alt="Co-occurrence Citation Quintuple"
        width="500"
        align="bottom"
      />
    </p>
    <p>
      In mid-2023, our DeepReport system underwent a major update, encompassing
      both data and model improvements. On the data front, we introduced a new
      version of the quintuple data (V202306), resulting in enhanced quality and
      a larger-scale dataset. The statistical summary of the new quintuple data
      (V202306) is presented as follows:
    </p>
    <table>
      <thead>
        <tr>
          <th>Discipline</th>
          <th>Quintuple</th>
          <th>Concept</th>
          <th>Concept Pair</th>
          <th>Total $p$</th>
          <th>Total $p_1$ \&amp; $p_2$</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Art</td>
          <td>7,510</td>
          <td>2,671</td>
          <td>5,845</td>
          <td>2,770</td>
          <td>7,060</td>
        </tr>
        <tr>
          <td>History</td>
          <td>5,287</td>
          <td>2,198</td>
          <td>4,654</td>
          <td>2,348</td>
          <td>5,764</td>
        </tr>
        <tr>
          <td>Philosophy</td>
          <td>45,752</td>
          <td>4,773</td>
          <td>25,935</td>
          <td>16,896</td>
          <td>29,942</td>
        </tr>
        <tr>
          <td>Sociology</td>
          <td>16,017</td>
          <td>4,054</td>
          <td>12,796</td>
          <td>7,066</td>
          <td>16,416</td>
        </tr>
        <tr>
          <td>Political Science</td>
          <td>67,975</td>
          <td>6,105</td>
          <td>42,411</td>
          <td>26,198</td>
          <td>53,933</td>
        </tr>
        <tr>
          <td>Business</td>
          <td>205,297</td>
          <td>9,608</td>
          <td>99,329</td>
          <td>62,332</td>
          <td>112,736</td>
        </tr>
        <tr>
          <td>Geography</td>
          <td>191,958</td>
          <td>12,029</td>
          <td>118,563</td>
          <td>42,317</td>
          <td>112,909</td>
        </tr>
        <tr>
          <td>Engineering</td>
          <td>506,635</td>
          <td>16,992</td>
          <td>249,935</td>
          <td>137,164</td>
          <td>273,894</td>
        </tr>
        <tr>
          <td>Geology</td>
          <td>365,183</td>
          <td>13,795</td>
          <td>190,002</td>
          <td>98,991</td>
          <td>222,358</td>
        </tr>
        <tr>
          <td>Medicine</td>
          <td>168,697</td>
          <td>13,014</td>
          <td>114,104</td>
          <td>42,535</td>
          <td>138,973</td>
        </tr>
        <tr>
          <td>Economics</td>
          <td>227,530</td>
          <td>9,461</td>
          <td>113,527</td>
          <td>68,607</td>
          <td>131,387</td>
        </tr>
        <tr>
          <td>Physics</td>
          <td>267,532</td>
          <td>10,831</td>
          <td>133,079</td>
          <td>84,824</td>
          <td>176,741</td>
        </tr>
        <tr>
          <td>Biology</td>
          <td>224,722</td>
          <td>15,119</td>
          <td>145,088</td>
          <td>59,210</td>
          <td>189,281</td>
        </tr>
        <tr>
          <td>Mathematics</td>
          <td>312,670</td>
          <td>17,751</td>
          <td>190,734</td>
          <td>95,951</td>
          <td>218,697</td>
        </tr>
        <tr>
          <td>Psychology</td>
          <td>476,342</td>
          <td>9,512</td>
          <td>194,038</td>
          <td>115,725</td>
          <td>212,180</td>
        </tr>
        <tr>
          <td>Computer Science</td>
          <td>531,654</td>
          <td>16,591</td>
          <td>244,567</td>
          <td>151,809</td>
          <td>238,091</td>
        </tr>
        <tr>
          <td>Environmental Science</td>
          <td>583,466</td>
          <td>11,002</td>
          <td>226,671</td>
          <td>94,474</td>
          <td>201,330</td>
        </tr>
        <tr>
          <td>Materials Science</td>
          <td>573,032</td>
          <td>17,098</td>
          <td>249,251</td>
          <td>145,068</td>
          <td>313,657</td>
        </tr>
        <tr>
          <td>Chemistry</td>
          <td>565,307</td>
          <td>13,858</td>
          <td>231,062</td>
          <td>108,637</td>
          <td>286,593</td>
        </tr>
        <tr>
          <td><strong>Total</strong></td>
          <td>5,342,566</td>
          <td>206,462</td>
          <td>2,591,591</td>
          <td>1,362,922</td>
          <td>2,941,942</td>
        </tr>
      </tbody>
    </table>
    <p>
      <a href="https://huggingface.co/datasets/Reacubeth/Quintuple"
        >Download from Huggingface</a
      >
    </p>
    <p>Download with git</p>
    <pre><code class="lang-bash">sudo apt-get <span class="hljs-keyword">install</span> git-lfs
# <span class="hljs-keyword">OR</span>
brew <span class="hljs-keyword">install</span> git-lfs

git lfs <span class="hljs-keyword">install</span>
git <span class="hljs-keyword">clone</span> https://huggingface.co/datasets/Reacubeth/Co-occurrenceCitationQuintuple
</code></pre>
    <h2 id="ethics-statement">Ethics Statement</h2>
    <p>
      The datasets used in our research are collected through open-source
      approaches. The whole process is conducted legally, following ethical
      requirements. As for the Turing Test in our study, all participants are
      well informed about the purpose of experiments and the usage of test data,
      and we would not leak out or invade their privacy.
    </p>
    <p>
      We see opportunities for researchers to apply the system to idea
      discovery, especially for interdisciplinary jobs. We encourage users to
      explore different combinations of subjects with the help of our system,
      making the most of its knowledge storage and thus maximizing the
      exploration ability of the system.
    </p>
    <p>
      The main focus of the system is to provide a possible direction for future
      research, but the effect of human researchers will never be neglected.
    </p>
    <p>
      The massive data from various disciplines behind the system makes it
      capable of viewing the knowledge of an area in a multi-dimensional
      perspective and thus helps promote the development of novel
      interdisciplinary. However, considering the risks of misinformation
      generated by NLP tools, the verbalization only contains possible insights
      into new ideas. Researchers must thoroughly consider whether an idea is
      feasible or leads to adverse societal effects.
    </p>
    <h2 id="acknowledgements">Acknowledgements</h2>
    <p>
      We would like to express our deepest gratitude to the scientists involved
      in the Deep-time Digital Earth program, whose contributions have been
      incredibly valuable. Additionally, we extend our thanks to Zhongmou He,
      Jia Guo, Zijun Di, Pandong Ma, Shengling Zhu, Yanpeng Li, Qi Li, Jiaxin
      Ding and Tao Shi from the IIOT Research Center at Shanghai Jiao Tong
      University for their unwavering support during the development of our
      system. This work was supported by NSF China (No.42050105, 62020106005,
      62061146002, 61960206002), Shanghai Pilot Program for Basic Research -
      Shanghai Jiao Tong University.
    </p>
    <h2 id="citation">Citation</h2>
    <p>
      If you use our work in your research or publication, please cite us as
      follows:
    </p>
    <pre><code>@inproceedings{xu2023exploring,
  title={Exploring and Verbalizing Academic Ideas by Concept Co-occurrence},
  author={Xu, Yi and Sheng, Shuqian and Xue, Bo and Fu, Luoyi and Wang, Xinbing and Zhou, Chenghu},
  booktitle={Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (ACL)},
  <span class="hljs-built_in">year</span>={<span class="hljs-number">2023</span>}
}

@inproceedings{xu2025deepreport,
  title={DeepReport: An AI-assisted Idea Generation System for Scientific Research},
  author={Xu, Yi and Fu, Luoyi and Sheng, Shuqian and Xue, Bo and Ding, Jiaxin and Zhou, Lei and Wang, Xinbing and Zhou, Chenghu},
  booktitle={ACM International Conference on Research and Development in Information Retrieval (SIGIR)},
  <span class="hljs-built_in">year</span>={<span class="hljs-number">2025</span>}
}</code></pre>

    <p>
      Please let us know if you have any questions or feedback. Thank you for
      your interest in our work!
    </p>
  </div>
</template>
<style>
.markdown-body {
  text-align: left;
  font-family: "Helvetica Neue", sans-serif;
  margin: auto;
  padding: 20px 20px 0;
  width: 70%;
  .title {
    margin: 1em 0;
    line-height: 26px;
    font-weight: 400;
    font-style: oblique;
  }
}
.markdown-body h1 {
  font-size: 2em;
  font-weight: bolder;
  margin: 0.67em 0;
}
.markdown-body h2 {
  font-size: 1.5em;
  font-weight: bold;
  margin: 0.83em 0;
}
.markdown-body h3 {
  font-size: 1.17em;
  font-weight: bolder;
  margin: 1em 0;
}
.markdown-body h4 {
  font-size: 1em;
  margin: 1.33em 0;
}
.markdown-body h5 {
  font-size: 0.83em;
  margin: 1.67em 0;
}
.markdown-body h6 {
  font-size: 0.67em;
  margin: 2.33em 0;
}
.markdown-body p {
  margin: 1em 0;
  line-height: 26px;
  font-family: "Helvetica Neue Light", "HelveticaNeue-Light", "Helvetica Neue", Calibri, Helvetica, Arial, sans-serif;
}
.markdown-body ul {
  margin: 1em 0;
  padding-left: 2em;
}
.markdown-body ol {
  margin: 1em 0;
  padding-left: 2em;
}
.markdown-body li {
  margin: 0.5em 0;
}
.markdown-body blockquote {
  margin: 1em 0;
  padding-left: 1em;
}
.markdown-body table {
  margin: 1em 0;
  border-collapse: collapse;
  border-spacing: 0;
  border: 1px solid #ddd;
}
.markdown-body table th {
  font-weight: bold;
  border: 1px solid #ddd;
  padding: 6px 13px;
}
.markdown-body table td {
  border: 1px solid #ddd;
  padding: 6px 13px;
}
.markdown-body img {
  max-width: 100%;
  box-sizing: border-box;
  background-color: #fff;
}
.markdown-body code {
  padding: 0;
  padding-top: 0.2em;
  padding-bottom: 0.2em;
  margin: 0;
  font-size: 85%;
  font-family: Consolas, "Liberation Mono", Menlo, Courier, monospace;
  color: #0d3349;
}
.markdown-body pre {
  background-color: rgba(27, 31, 35, 0.05);
  word-wrap: normal;
  padding: 16px;
  overflow: auto;
  margin-top: 10px;
  margin-bottom: 10px;
}
.markdown-body a {
  background-color: transparent;
  text-decoration: none;
  color: #0090ff;
}

@media screen and (min-width: 1200px) {
}
@media screen and (max-width: 1200px) {
}
@media screen and (max-width: 992px) {
  .markdown-body {
    width: 70%;
  }
}
@media screen and (max-width: 768px) {
  .markdown-body {
    width: 85%;
  }
}

</style>
<script>
</script>
