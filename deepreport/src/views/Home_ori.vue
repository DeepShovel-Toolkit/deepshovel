<template>
  <div class="dashboard-editor-container"  v-loading="loading">
    <el-row>
      <!-- ********左侧面板******** -->
      <el-col :span="12">
        <!-- 搜索框 -->
        <section class="input-box">
          <el-input v-model="keywords" :placeholder="placeholder"></el-input>
          <el-date-picker v-model="date" type="date" placeholder="Choose Date" value-format="yyyy-MM-dd">
          </el-date-picker>
          <el-button
            type="primary"
            @click="getPathData"
            style="margin-left: 24px"
            >Search</el-button
          >
        </section>
        <!-- Recommendation -->
        <section class="link-list">
          <span>Recommendation:</span>
          <span
            class="recm-item"
            v-for="item in linkList"
            :key="item"
            @click="searchReport(item)"
            >{{ item }}</span
          >
        </section>
        <!-- 卡片list -->
        <section class="card-list-box">
          <VuePerfectScrollbar>
            <ul class="info-list">
              <li
                v-for="(item, index) in infoList"
                :key="index"
                class="info-item"
              >
                <span class="paper_title">{{ item.title }}</span
                ><br />
                <span class="paper_date">{{ item.date }}</span
                ><br />
                <span class="paper_conclusion">{{ item.abstract }}</span
                ><br />
              </li>
            </ul>
          </VuePerfectScrollbar>
        </section>
        <!-- d3图 -->
        <section class="map-box" id="map">
          <!-- 图形，代码位置：./src/conponents/Map.vue -->
          <!-- <Map :links="links"></Map> -->
          <NetworkMap :links="links"></NetworkMap>
        </section>
      </el-col>
      <!-- ********右侧面板******** -->
      <el-col :span="12">
        <section class="theme-box" v-loading="textLoading">
          <p class="title">Summary:</p>
          <VuePerfectScrollbar>
            <article class="theme-text">
              <!-- {{ summary_text }} -->
              <li class="summary-list" v-for="(item, index) in summaryList" :key="index">{{ item }}</li>
            </article>
          </VuePerfectScrollbar>
        </section>
        <section class="text-box" v-loading="textLoading">
          <p class="title">Conclusion:</p>
          <VuePerfectScrollbar>
            <article class="text-content">
              {{ conclusion_text }}
            </article>
          </VuePerfectScrollbar>
        </section>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import VuePerfectScrollbar from "vue-perfect-scrollbar";
// import Map from "@/components/Map";
import NetworkMap from "@/components/NetworkMap";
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
      // G3图形相关变量
      links: [],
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
      summary_text: "",
      summaryList: []
    };
  },
  components: {
    // Map,
    NetworkMap,
    VuePerfectScrollbar,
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
      this.links = [];
    },
    getPathData() {
      this.resetData();
      this.keywords = this.keywords || this.placeholder;
      console.log('date', this.date)
      this.loading = true;
      const param = this.date ? `keywords=${this.keywords}&limit=8&date=${this.date}` : `keywords=${this.keywords}&limit=8`
      // 在这里调接口
      axios
        .get(
          `//your-api-domain.com/api/v1/get_path?${param}`
        )
        .then((res) => {
          // handle success
          // 在这里赋值links和infoList
          this.links = res.data.graph;
          this.infoList = res.data.paper_ls;
          this.conclusion_text = res.data.conclusion;
          // this.summary_text = res.data.summary;
          this.summaryList = res.data.summary
          console.log("res", res);
          this.loading = false;
          this.textLoading = false;
        });
    },

    searchReport(item) {
      this.keywords = item;
      this.getPathData();
    },
  },
};
</script>

<style lang="less">
.dashboard-editor-container {
  .el-button--primary {
    color: #fff;
    background-color: rgb(48, 65, 86) !important;
    border-color: rgb(48, 65, 86) !important;
  }
  .el-button--primary:focus,
  .el-button--primary:hover {
    background: #55667b !important;
    border-color: #55667b !important;
    color: #fff;
  }
  .el-input.is-active .el-input__inner,
  .el-input__inner:focus {
    border-color: rgb(48, 65, 86) !important;
    outline: 0;
  }
}
</style>
<style lang="less" scoped>
.dashboard-editor-container {
  padding: 32px;
  background-color: rgb(240, 242, 245);
  position: relative;
  height: calc(100vh - 64px);
  text-align: left;
  .el-row {
    height: 100%;
  }
  .el-col {
    padding: 24px;
    height: 100%;
    &:last-child {
      border-left: 1px solid #aaa;
    }
  }
  .input-box {
    display: flex;
    align-items: center;
    margin-bottom: 8px;
    .el-input {
      margin-right: 12px;
    }
  }
  .link-list {
    margin-bottom: 24px;
    font-size: 14px;
    span {
      margin-right: 12px;
      color: #304156;
    }
    .recm-item {
      &:hover {
        text-decoration: underline;
        cursor: pointer;
      }
    }
  }
  .current-path-box {
    margin-bottom: 32px;
    height: 140px;
  }
  .paper_title {
    font-size: 15px;
    color: #4f6ebd;
  }
  .paper_date {
    font-size: 10px;
    color: #55667b;
  }
  .paper_conclusion {
    font-size: 5px;
    color: #4b4747;
  }

  .current-path-box,
  .card-list-box,
  .text-box,
  .theme-box,
  .map-box {
    background: #fff;
    border-radius: 4px;
    padding: 12px;
    li {
      &:hover {
        background: #f0f2f540;
        cursor: pointer;
      }
    }
  }
  .theme-box {
    // 这里改theme高度
    height: calc(60% - 28px);
    margin-bottom: 32px;
    .ps-container {
      height: calc(100% - 30px);
      margin-top: 12px;
    }
    .theme-text {
      font-family: Arial;
      font-size: 18px;
      text-indent: 18px;
      line-height: 22px;
    }
  }
  .summary-list {
    list-style: none;
    border: 1px solid #eef1f3;
    margin-bottom: 12px;
    padding: 6px;
    font-size: 16px;
    border-radius: 4px;
  }
  .text-box {
    // 这里改text高度
    height: calc(40% - 28px);
    .ps-container {
      height: calc(100% - 30px);
      margin-top: 12px;
    }
    .text-content {
      font-family: Arial;
      font-size: 16px;
      line-height: 22px;
      text-indent: 18px;
      margin-bottom: 4px;
    }
  }
  .card-list-box {
    // 这里改卡片高度
    height: 200px;
    .ps-container {
      width: 100%;
      overflow-y: hidden;
    }
    .info-list {
      height: 100%;
      display: flex;
      .info-item {
        height: 100%;
        // 这里改卡片宽度
        width: 200px;
        padding: 12px;
        margin-right: 12px;
        flex-shrink: 0;
        box-sizing: border-box;
        border: 1px solid #eef1f3;
        border-radius: 4px;
      }
    }
  }
  .map-box {
    // 这里改map高度，卡片高度改变，需要改map高度
    height: calc(100% - 322px);
    margin-top: 12px;
  }
  .ps-container {
    height: 100%;
  }
  .activePath {
    background: #f0f2f5 !important;
  }
  .title {
    font-size: 18px;
    font-weight: 600;
  }
}
</style>
