<template>
  <div class="dashboard-editor-container">
    <el-row>
      <el-col :span="12">
        <section class="input-box">
          <el-input v-model="keywords" :placeholder="placeholder"></el-input>
          <el-button type="primary" @click="getPathData">Search</el-button>
        </section>
        <section class="link-list">
          <span>Recommendation:</span>
          <span
            class="recm-item"
            v-for="item in linkList"
            :key="item"
            @click="searchPath(item)"
            >{{ item }}</span
          >
        </section>
        <section class="path-list-box" v-loading="loading">
          <VuePerfectScrollbar>
            <ul v-if="pathList.length">
              <li
                :class="{
                  activePath: currentPath && item.id === currentPath.id,
                }"
                v-for="item in pathList"
                :key="item.id"
                @click="selectNode(item)"
              >
                <Node
                  :nodeData="item"
                  :lastNode="lastNode"
                  @lastSelectedNode="lastSelectedNode"
                  :isSelected="false"
                />
              </li>
            </ul>
          </VuePerfectScrollbar>
        </section>
      </el-col>
      <el-col :span="12">
        <section class="current-path-box">
          <p class="title">Path:</p>
          <Node v-if="currentPath" :nodeData="currentPath" :isSelected="true" />
        </section>
        <section class="theme-box" v-loading="textLoading">
          <p class="title">Theme:</p>
          <VuePerfectScrollbar>
            <article class="theme-text">
              {{ theme }}
            </article>
          </VuePerfectScrollbar>
        </section>
        <section class="text-box" v-loading="textLoading">
          <p class="title">Text:</p>
          <VuePerfectScrollbar>
            <article
              class="text-content"
              v-for="(item, index) in textList"
              :key="index"
            >
              {{ item }}
            </article>
          </VuePerfectScrollbar>
        </section>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import Node from "@/components/Node";
import VuePerfectScrollbar from "vue-perfect-scrollbar";
import G6 from "@antv/g6";
const axios = require("axios");
const fittingString = (str, maxWidth, fontSize) => {
  let currentWidth = 0;
  let res = str;
  const pattern = new RegExp("[\u4E00-\u9FA5]+"); // distinguish the Chinese charactors and letters
  str.split("").forEach((letter, i) => {
    if (currentWidth > maxWidth) return;
    if (pattern.test(letter)) {
      // Chinese charactors
      currentWidth += fontSize;
    } else {
      // get the width of single letter according to the fontSize
      currentWidth += G6.Util.getLetterWidth(letter, fontSize);
    }
    if (currentWidth > maxWidth) {
      res = `${str.substr(0, i)}\n${str.substr(i)}`;
    }
  });
  return res;
};
export default {
  name: "DashboardAdmin",
  data() {
    return {
      keywords: "",
      placeholder: "vaccine",
      pathList: [],
      text: "",
      currentPath: null,
      lastNode: null,
      loading: false,
      textLoading: false,
      linkList: [
        "vaccine",
        "lockdown",
        "mental health",
        "women",
        "population",
        "suicide",
      ],
      textList: [],
      theme: "",
      textData: {
        nodes_ls: [
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
          [
            "Distance",
            "attribute",
            "participants",
            "results",
            "predictions",
            "groups",
            "vaccine",
          ],
        ],
        paper_id_ls: [
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
          ["2784510", "51260", "51260", "11301941", "997709", "19771999"],
        ],
        path_id_ls: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        rel_ls: [
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
          [
            "measure",
            "randomize",
            "individually yield",
            "compare",
            "make",
            "receive",
          ],
        ],
      },
    };
  },
  components: {
    Node,
    VuePerfectScrollbar,
  },
  mounted() {
    // this.getPathData();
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
      this.theme = "";
    },
    getPathData() {
      this.resetData();
      // this.handleListData(this.textData);
      this.keywords = this.keywords || this.placeholder;
      this.loading = true;
      axios
        .get(
          `//deepreport.acemap.cn/api/v1/get_path?keywords=${this.keywords}&limit=10`
        )
        .then((response) => {
          // handle success
          this.handleListData(response.data);
          this.loading = false;
        });
    },
    getText(id) {
      this.textLoading = true;
      axios
        .get(
          `//your-api-domain.com/api/v1/get_report_from_path?path_id=${id}`
        )
        .then((response) => {
          // handle success
          this.textList = response.data.report;
          this.theme = response.data.theme;
          this.textLoading = false;
        });
    },
    searchPath(item) {
      this.keywords = item;
      this.getPathData();
    },
    handleListData(data) {
      const { nodes_ls, paper_id_ls, path_id_ls, rel_ls } = data;
      path_id_ls.forEach((id, index) => {
        const nodeList = nodes_ls[index] || [];
        const edgeList = rel_ls[index] || [];
        const paperList = paper_id_ls[index] || [];
        this.pathList.push({
          id: id,
          nodes: this.handleNodeDate(nodeList),
          edges: this.handleEdgeData(edgeList, paperList),
        });
      });
      // `nodeItem${id}`
    },
    handleNodeDate(nodeList) {
      const nodes = [];
      const keywordsList = this.keywords.split(",");
      nodeList.forEach((node, index) => {
        const item = {
          id: index + "",
          size: 30,
          style: {
            lineWidth: 2,
            fill: "#DEE9FF",
            stroke: "#5B8FF9",
          },
          // label: node,
          label: fittingString(node, 100, 12),
          labelCfg: {
            position: "bottom",
            style: {
              fontSize: 12,
            },
          },
        };
        if (keywordsList.includes(node)) {
          item.labelCfg.style.fill = "#D00000";
          item.style = {
            fill: "#ecb6b6",
            stroke: "#D00000",
            lineWidth: 2,
          };
        }
        nodes.push(item);
      });
      // if (nodes[0]) nodes[0].x = 0
      return nodes;
    },
    handleEdgeData(edgeList, paperList) {
      const edges = [];
      edgeList.forEach((edge, index) => {
        edges.push({
          id: "edge" + index,
          source: index + "",
          target: String(index + 1),
          // label: edge,
          label: fittingString(edge, 50, 12),
          paperId: paperList[index],
          style: {
            endArrow: true,
          },
          labelCfg: {
            refY: 10,
            style: {
              fontSize: 12,
              fill: "#417BFF",
            },
          },
        });
      });
      return edges;
    },
    selectNode(item) {
      this.currentPath = null;
      this.currentPath = item;
      this.getText(item.id);
    },
    lastSelectedNode(data) {
      this.lastNode = data;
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
      margin-right: 36px;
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
  .current-path-box,
  .path-list-box,
  .text-box,
  .theme-box {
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
    height: 104px;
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
  .text-box {
    height: calc(100% - 358px);
    .ps-container {
      height: calc(100% - 30px);
      margin-top: 12px;
    }
    .text-content {
      font-family: Arial;
      font-size: 18px;
      line-height: 22px;
      text-indent: 18px;
      margin-bottom: 4px;
    }
  }
  .path-list-box {
    height: calc(100% - 88px);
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
