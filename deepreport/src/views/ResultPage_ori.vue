<template>
  <div class="result-page-container" v-loading="loading">
    <div class="result-box">
      <section class="search-box">
        <el-autocomplete
          style="width: 100%"
          class="inline-input"
          v-model="keywords"
          prefix-icon="el-icon-search"
          :fetch-suggestions="querySearch"
          placeholder="More than your input"
          @keyup.enter.native="getPathData"
        ></el-autocomplete>

        <!-- <el-date-picker
          v-model="date"
          type="date"
          placeholder="Choose Date"
          value-format="yyyy-MM-dd"
        >
        </el-date-picker> -->
        <el-button @click="getPathData">SEARCH</el-button>
      </section>
      <section
        class="content-section"
        v-if="summaryList.length && !keywordsFilter(keywords).isSensitive"
      >
        <!-- && links.length -->
        <el-row :gutter="32">
          <el-col :span="14">
            <el-card class="summary-article panel" style="padding: 0px 10px">
              <h3 class="title clearfix" slot="header">
                <i class="el-icon-document"></i> Insights
                <span style="font-size: small; color: #aaaaaa"
                  ><i class="el-icon-info"></i> extractive sentences from
                  original papers (click the following insights)</span
                >
              </h3>
              <VuePerfectScrollbar
                style="height: calc(100% - 100px); padding: 20px"
              >
                <article>
                  <p
                    v-for="(item, index) in summaryList"
                    :key="index"
                    class="content"
                    style="color: #606266; font-size: small; cursor: pointer"
                    @click.prevent="linkToPaper(index)"
                  >
                    {{ item }}
                  </p>
                  <!-- <div v-for="(item, index) in summaryList" :key="index">
                    <p class="content">
                      {{ item }}
                    </p>
                    <hr v-show="index !== summaryList.length - 1" />
                  </div> -->
                </article>
              </VuePerfectScrollbar>
            </el-card>
            <el-card class="conclusion-article panel" style="padding: 0px 10px">
              <h3
                class="title clearfix"
                slot="header"
                :class="progressObj.class"
              >
                <el-tooltip
                  class="item"
                  effect="light"
                  content="Reliability Score: Deep Report comprehensively considers the characteristics of each dimension of the papers it studies and scores the generated summary."
                  placement="bottom-end"
                >
                  <el-progress
                    type="circle"
                    :percentage="confidence"
                    :format="showPercentage"
                    style="vertical-align: middle; margin-right: 8px"
                    :color="progressObj.color"
                  ></el-progress>
                </el-tooltip>
                <span>
                  Conclusion
                  <span style="font-size: small; color: #aaaaaa"
                    ><i class="el-icon-info"></i> generative summary</span
                  >
                </span>
              </h3>
              <VuePerfectScrollbar
                style="height: calc(100% - 100px); padding: 20px"
              >
                <div
                  class="content"
                  v-if="!conclusion_text"
                  style="text-align: center"
                >
                  <el-progress
                    type="circle"
                    :percentage="percentage"
                  ></el-progress>
                </div>
                <p
                  class="content"
                  style="color: #606266; font-size: small"
                  v-else
                >
                  {{ conclusion_text }}
                </p>
              </VuePerfectScrollbar>
            </el-card>
          </el-col>
          <el-col :span="10">
            <el-card class="fields-keywords panel" style="padding: 0px 10px">
              <h3 class="title" slot="header">
                <i class="el-icon-data-analysis"></i> Related Fields
                <span style="font-size: small; color: #aaaaaa"
                  ><i class="el-icon-info"></i> click the following tags to
                  discover more</span
                >
              </h3>
              <VuePerfectScrollbar
                style="height: calc(100% - 80px); padding: 8px 18px"
              >
                <el-button
                  type="primary"
                  v-for="item in fieldList"
                  :key="item"
                  @click="searchReport(item)"
                  >{{ item }}</el-button
                >
              </VuePerfectScrollbar>
            </el-card>

            <div id="chart" class="panel chart-panel">
              <BasicChart :year_freq="year_freq" />
            </div>

            <div id="map" class="panel map-panel">
              <!-- <NetworkMap :links="links"></NetworkMap> -->
              <FisheyeMap :links="links" />
            </div>
          </el-col>
        </el-row>
      </section>
      <section class="content-section" v-if="infoList.length">
        <el-card
          class="box-card"
          :id="`link${index}`"
          v-for="(item, index) in infoList"
          :key="index"
          style="margin-bottom: 20px; padding: 0px 10px"
          :class="{ 'active-card': activeIndex === index }"
        >
          <div slot="header" class="clearfix">
            <h3 class="title hover-underline" @click="redirectPaper(item)">
              {{ item.title }}
            </h3>
            <p>
              <span class="author_prefix"
                ><i class="el-icon-user" style="color: #2f44ff"></i></span
              ><span class="author" v-if="item.author && item.author.length">
                {{ item.author.join(", ") }}
              </span>
            </p>
            <span class="year" v-show="item.journal"
              ><i class="el-icon-notebook-2"></i>{{ " " + item.journal }}</span
            >
            <span class="year" v-if="item.field && item.field.length">
              <i class="el-icon-aim"></i
              >{{ " " + item.field.slice(0, 3).join(", ") }}
            </span>
            <span class="year"
              ><i class="el-icon-date"></i> {{ " " + item.year }}</span
            >
            <span class="year"
              ><i class="el-icon-link"></i>{{ " " + item.citations }}</span
            >
          </div>
          <p class="content" style="color: #606266; font-size: small">
            {{ item.abstract.slice(0, 800) + " ..." }}
          </p>
        </el-card>
      </section>
    </div>
  </div>
</template>
<script>
import VuePerfectScrollbar from "vue-perfect-scrollbar";
// import Map from "@/components/Map";
// import NetworkMap from "@/components/NetworkMap";
import FisheyeMap from "@/components/FisheyeMap";
import BasicChart from "@/components/BasicChart";
const axios = require("axios");
export default {
  name: "DashboardAdmin",
  data() {
    return {
      keywords: "",
      date: "",
      placeholder: "vaccine",
      pathList: [],
      text: "",
      currentPath: null,
      lastNode: null,
      loading: false,
      textLoading: false,
      // G6图形相关变量
      // links: [],
      links: {},
      //G2Chart相关变量
      year_freq: [],
      // paper_ls 变量
      infoList: [],
      linkList: [
        "vaccine",
        "lockdown",
        "mental health",
        "women",
        "population",
        "suicide",
      ],
      conclusion_text: "",
      confidence: 80,
      summary_text: "",
      summaryList: [],
      summaryPos: [],
      activeIndex: -1,
      fieldList: [],
      percentage: 0,
      timer: null,
      hint_ls: [
        { value: "the research of COVID-19 in the future" },
        {
          value: "the artificial intelligence in America or the United States",
        },
        { value: "the development of artificial intelligence in China" },
        { value: "How will artificial intelligence develop in the future?" },
        { value: "the brief history of artificial intelligence" },
        { value: "fairness of vaccine distribution" },
        {
          value: "What do we know about asymptomatic transmission of COVID-19?",
        },
        {
          value:
            "What is the effectiveness of drugs being developed to treat COVID-19 patients?",
        },
        { value: "How do geological plates change?" },
        { value: "Carbonate Rock" },
        { value: "Chinese Culture" },
      ],
      sensitiveWords: ["jinping xi", "xi jinping", "chinese navy"],
    };
  },
  components: {
    // Map,
    // NetworkMap,
    VuePerfectScrollbar,
    FisheyeMap,
    BasicChart,
  },
  mounted() {
    this.keywords = this.$route.query.q || "";
    this.getPathData();
  },
  computed: {
    progressObj() {
      let progressObj = {
        color: "rgb(33, 150, 83)",
        class: "success",
      };
      if (this.confidence < 60) {
        progressObj = {
          color: "rgb(235, 87, 87)",
          class: "error",
        };
      } else if (this.confidence >= 60 && this.confidence < 80) {
        progressObj = {
          color: "rgb(242, 201, 76)",
          class: "warning",
        };
      } else {
        progressObj = {
          color: "rgb(33, 150, 83)",
          class: "success",
        };
      }
      return progressObj;
    },
  },
  methods: {
    resetData() {
      this.pathList = [];
      this.text = "";
      this.currentPath = null;
      this.lastNode = null;
      this.loading = false;
      this.textLoading = false;
      this.textList = [];
      // this.links = [];
      this.links = {};
      this.year_freq = [];
      this.infoList = [];
    },
    replaceRouter() {
      if (this.keywords !== this.$route.query.q) {
        const path = this.$route.path;
        this.$router.replace({
          path,
          query: {
            q: this.keywords,
          },
        });
      }
    },
    querySearch(queryString, cb) {
      var hint_ls = this.hint_ls;
      var results = queryString
        ? hint_ls.filter(this.createFilter(queryString))
        : hint_ls;
      // 调用 callback 返回建议列表的数据
      cb(results);
    },
    createFilter(queryString) {
      return (hint_ls) => {
        return (
          hint_ls.value.toLowerCase().indexOf(queryString.toLowerCase()) === 0
        );
      };
    },
    getPathData() {
      if (!this.keywords) {
        this.$notify({
          title: "Warning",
          message: "Please input something",
          type: "warning",
        });
        return;
      }
      this.replaceRouter();
      this.resetData();
      this.keywords = this.keywords || this.placeholder;
      const keywords = this.keywordsFilter(this.keywords).oriWords;
      this.loading = true;
      const param = this.date
        ? `keywords=${keywords}&limit=8&date=${this.date}`
        : `keywords=${keywords}&limit=8`;
      // 在这里调接口
      axios
        // .get(`/deepreport/api/v1/get_report?${param}`)
        .get(`//deepreport.acemap.cn/api/v1/get_report?${param}`)
        .then((res) => {
          // handle success
          // 在这里赋值links和infoList
          // this.links = res.data.graph;
          this.links = res.data.graph2;
          this.infoList = res.data.paper_ls;
          // this.conclusion_text = "Waiting...";
          // this.conclusion_text = res.data.conclusion;
          // this.summary_text = res.data.summary;
          this.summaryList = res.data.summary;
          this.summaryPos = res.data.summary_pos;
          this.fieldList = res.data.fields_ls.slice(0, 20);
          this.year_freq = res.data.year_freq;
          this.loading = false;
          this.textLoading = false;
          this.getConclusion();
        })
        .catch(() => {
          this.loading = false;
          this.this.percentage = 0;
          if (this.timer) {
            clearInterval(this.timer);
          }
          this.$notify({
            title: "Error",
            message: "Please try again!",
            type: "error",
          });
        });
    },

    getConclusion() {
      this.timer = setInterval(this.addPercentage, 300);
      this.keywords = this.keywords || this.placeholder;
      const keywords = this.keywordsFilter(this.keywords).oriWords;
      const param = this.date
        ? `keywords=${keywords}&limit=8&date=${this.date}`
        : `keywords=${keywords}&limit=8`;
      // 在这里调接口
      axios
        .get(`//your-api-domain.com/api/v1/get_conclusion?${param}`)
        .then((res) => {
          // handle success
          // 在这里赋值links和infoList
          this.percentage = 100;
          this.conclusion_text = res.data.conclusion;
          this.confidence = res.data.confidence || 80;
          this.percentage = 0;
          if (this.timer) {
            clearInterval(this.timer);
          }
        })
        .catch(() => {
          this.loading = false;
          this.percentage = 0;
          if (this.timer) {
            clearInterval(this.timer);
          }
          this.$notify({
            title: "Error",
            message: "Please try again!",
            type: "error",
          });
        });
    },

    searchReport(item) {
      this.keywords = item;
      this.getPathData();
    },
    redirectPaper(item) {
      if (item.url) {
        window.open(item.url);
      }
    },
    addPercentage() {
      if (this.percentage < 99) {
        const data = Math.round(Math.random() + 3);
        this.percentage =
          this.percentage + data < 99 ? this.percentage + data : 99;
      }
    },
    showPercentage() {
      return this.confidence;
    },
    linkToPaper(index) {
      this.activeIndex = this.summaryPos[index];
      const id = `link${this.summaryPos[index]}`;
      // console.log('this.activeIndex', this.activeIndex, id, index, this.summaryPos)
      const anchorElement = document.getElementById(id);
      if (anchorElement) {
        // anchorElement.scrollIntoView()
        const top = anchorElement.offsetTop;
        window.scrollTo({ top: top - 100, behavior: "smooth" });
      }
    },
    // keywords过滤
    keywordsFilter(words) {
      const lower = words.toLowerCase();
      // 是否为敏感词
      let isSensitive = false;
      // 含有‘debug’字样的删除‘debug’字样
      let oriWords = words;
      this.sensitiveWords.forEach((i) => {
        if (lower.match(i)) {
          if (words.search("debug") === 0) {
            oriWords = words.replace("debug", "");
          } else {
            isSensitive = true;
          }
        }
      });
      return {
        isSensitive,
        oriWords,
      };
    },
  },
};
</script>

<style lang="less">
.result-page-container {
  .search-box {
    .el-input__inner {
      /* width: 920px; */
      height: 64px;
      background: #ffffff;
      box-shadow: 0px 4px 4px rgba(0, 0, 0, 0.25);
      border-radius: 5px;
      font-size: 18px;
      border: none;
      padding-left: 48px;
    }
    .el-input__prefix {
      left: 16px;
      top: 2px;
      transition: all 0.3s;
      font-size: 24px;
      // color: #2F44FF;
      color: #2f44ff;
    }
  }
  .summary-article,
  .conclusion-article,
  .fields-keywords {
    .el-card__header {
      padding: 12px 20px;
    }
    .el-card__body {
      height: 100%;
      padding: 0;
    }
    .title {
      .el-progress-circle {
        height: 30px !important;
        width: 30px !important;
      }
      &.warning {
        .el-progress__text {
          color: rgb(242, 201, 76);
        }
      }
      &.success {
        .el-progress__text {
          color: rgb(33, 150, 83);
        }
      }
      &.error {
        .el-progress__text {
          color: rgb(235, 87, 87);
        }
      }
    }
  }
}
</style>
<style lang="less" scoped>
.result-page-container {
  // background: #fefcff;
  background: #f8fbff;
  font-family: "Open Sans", sans-serif;
  min-height: calc(100vh - 64px);
  .result-box {
    padding: 32px 0;
    margin: auto;
    width: 1440px;
    text-align: left;
  }
  .search-box {
    display: flex;
    align-items: center;
    .el-button {
      height: 64px;
      // background: #f0d7ff;
      background: #c6e3ff;
      border-radius: 4px;
      border: none;
      margin-left: 18px;
      font-family: "Source Sans Pro", "PingFang SC";
      font-weight: bold;
      font-size: 24px;
      color: #000;
      box-shadow: 0px 4px 4px rgba(0, 0, 0, 0.25);
    }
    .el-date-editor.el-input {
      width: 256px;
      margin-left: 18px;
    }
  }
  .content-section {
    margin-top: 32px;
    .active-card {
      background: #e8f4ff;
      font-weight: bold;
    }
    .panel {
      background: #ffffff;
      box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.25);
      border-radius: 5px;
    }
    article {
      //   padding: 8px 0;
    }
    .title {
      font-weight: bold;
      font-size: 18px;
      line-height: 24px;
      color: #000000;
      // margin-bottom: 6px;
      font-family: "Muli", sans-serif;
    }
    .year {
      font-size: 10px;
      line-height: 18px;
      color: #4a4a4a;
      margin-right: 20px;
    }
    .author_prefix {
      font-size: 10px;
      line-height: 18px;
      color: #4a4a4a;
    }
    .author {
      font-size: 10px;
      line-height: 24px;
      color: #2f44ff;
    }
    .content {
      font-family: "Open Sans", sans-serif;
      font-size: 14px;
      line-height: 24px;
      color: #000000;
    }
    .map-panel {
      height: 374px;
      margin-top: 16px;
    }
    .chart-panel {
      height: 100px;
      padding: 10px;
      margin-top: 16px;
    }
    .list-panel {
      padding: 24px 48px;
      font-size: 16px;
      line-height: 24px;
      margin-bottom: 24px;
    }
    .summary-article {
      height: 400px;
      // padding: 12px 0;
      box-sizing: border-box;
      .content {
        padding: 4px 6px;
        margin-bottom: 8px;
        &:nth-child(even) {
          background: rgba(198, 227, 255, 40%);
        }
        &:nth-child(odd) {
          background: #f8fbff;
        }
      }
    }
    .conclusion-article {
      height: 300px;
      // padding: 12px 0;
      margin-top: 16px;
      box-sizing: border-box;
    }
    .fields-keywords {
      padding: 10px 0;
      height: 190px;
      box-sizing: border-box;
      .el-button {
        color: #2f44ff;
        // background: rgba(240, 215, 255, 50%);
        background: rgba(198, 227, 255, 50%);
        border: none;
        margin: 3px;
        padding: 10px;
        font-size: small;
      }
    }
  }
  .hover-underline {
    &:hover {
      text-decoration: underline;
      cursor: pointer;
    }
  }
  .href-link {
    text-decoration: none;
  }
  .hover-style {
    cursor: pointer;
  }
}
</style>
