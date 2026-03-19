<!--
  Copyright (C) 2025 Deep Report Contributors
  
  This program is free software: you can redistribute it and/or modify
  it under the terms of the GNU Affero General Public License as published
  by the Free Software Foundation, either version 3 of the License, or
  (at your option) any later version.
  
  This program is distributed in the hope that it will be useful,
  but WITHOUT ANY WARRANTY; without even the implied warranty of
  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
  GNU Affero General Public License for more details.
  
  You should have received a copy of the GNU Affero General Public License
  along with this program.  If not, see <https://www.gnu.org/licenses/>.
  
  Academic References:
  @inproceedings{xu2023exploring, 
     title={Exploring and Verbalizing Academic Ideas by Concept Co-occurrence}, 
     author={Xu, Yi and Sheng, Shuqian and Xue, Bo and Fu, Luoyi and Wang, Xinbing and Zhou, Chenghu}, 
     booktitle={Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (ACL)}, 
     year={2023 } 
  } 
  
  @inproceedings{xu2025deepreport, 
     title={DeepReport: An AI-assisted Idea Generation System for Scientific Research}, 
     author={Xu, Yi and Fu, Luoyi and Sheng, Shuqian and Xue, Bo and Ding, Jiaxin and Zhou, Lei and Wang, Xinbing and Zhou, Chenghu}, 
     booktitle={ACM International Conference on Research and Development in Information Retrieval (SIGIR)}, 
     year={2025 } 
  } 
  
  Copyright belongs to ACEmap, Shanghai Jiao Tong University
-->
<template>
  <div class="result-page-container">
    <el-carousel
      v-if="loading"
      arrow="always"
      indicator-position="outside"
      height="70vh"
      style="margin: 5rem 8rem 10rem 8rem"
    >
      <el-carousel-item>
        <div class="img_text">
          <el-image
            fit="contain"
            style="
              flex: 1 1 300px; /* 图片在宽度上至少300px，并且可以扩展 */
              max-width: 50%; /* 图片最大宽度为50% */
            "
            :src="img_deepreport"
          ></el-image>
          <p class="ppt-textStyle">
            🔍 Retrieve Relevant Papers from All Domains<br />
            🌟 Explore Existing Concepts and Knowledge <br />
            🚀 Discover Potential Concepts Connections <br />
            📝 Generate New Ideas <br />
          </p>
        </div>
        <h3>DeepReport is running, please wait a minute...</h3>
      </el-carousel-item>
      <el-carousel-item>
        <div class="img_text">
          <el-image
            fit="contain"
            style="
              flex: 1 1 300px; /* 图片在宽度上至少300px，并且可以扩展 */
              max-width: 50%;
              margin-left: 100px;
            "
            :src="img_acemap"
          ></el-image>
          <p class="ppt-textStyle">
            Acemap, containing 260 million papers and 95 million scholars, is a
            mapmatic academic system that fully discovered the connection and
            its evolving feature among researchers, papers, and topics in
            scholarly data.
          </p>
        </div>
        <h3>DeepReport is running, please wait a minute...</h3>
      </el-carousel-item>
      <el-carousel-item>
        <div class="img_text">
          <el-image
            fit="contain"
            style="flex: 1 1 300px; max-width: 30%; margin-left: 100px"
            :src="img_quintuple"
          ></el-image>
          <p class="ppt-textStyle">
            👉🏻 This is the official website for the paper
            <span style="font-style: oblique; font-weight: bold">
              "Exploring and Verbalizing Academic Ideas by Concept
              Co-occurrence"</span
            >
            by Yi Xu, Shuqian Sheng, Bo Xue, Luoyi Fu, Xinbing Wang, and Chenghu
            Zhou. The paper proposes a framework based on concept co-occurrence
            for academic inspiration, assisting researchers in discovering new
            ideas.
          </p>
        </div>
        <h3>DeepReport is running, please wait a minute...</h3>
      </el-carousel-item>
    </el-carousel>
    <el-container
      v-loading="loading"
      element-loading-text="DeepReport is running..."
    >
      <el-main style="margin: 0 10px 0 10px; padding: 0">
        <div class="result-panel">
          <section class="search-box">
            <el-tooltip
              class="item"
              effect="light"
              placement="top"
              v-model="tooltip_visible"
              :disabled="tooltip_disable"
              :manual="true"
            >
              <div slot="content">
                Enter keywords or phrases to find relevant researches. The main
                result is an evolving concept graph.<br />
                The dynamic dashed lines are model predicted relations.
              </div>
              <el-autocomplete
                :readonly="lowAuth"
                class="search-input-box"
                v-model="keywords"
                prefix-icon="el-icon-search"
                :fetch-suggestions="querySearch"
                placeholder="More than your input (ENGLISH ONLY)"
                @keyup.enter.native="searchReport"
              ></el-autocomplete>
            </el-tooltip>

            <!-- <el-date-picker
          v-model="date"
          type="date"
          placeholder="Choose Date"
          value-format="yyyy-MM-dd"
        >
        </el-date-picker> -->
            <el-button
              @click="searchReport"
              style="
                box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
                background-color: #2d92ff;
                color: #fff;
                font-weight: bolder;
                font-family: 'Helvetica Neue', sans-serif;
                margin-left: 10px;
              "
              icon="el-icon-search"
              ><span class="search-button-text">
                {{ $t('search').search }}</span></el-button
            >
            <el-tooltip
              class="item"
              effect="light"
              content="You are free to download the results as a PDF file."
              placement="top-end"
              v-model="tooltip_visible"
              :disabled="tooltip_disable"
              :manual="true"
            >
              <el-button
                class="download_button"
                @click="download_file"
                :loading="this.fileisLoading"
                v-show="conclusion_text !== '' || tooltip_visible"
                style="
                  box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
                  background-color: #5c92ff;
                  color: #fff;
                  font-weight: bolder;
                  font-family: 'Helvetica Neue', sans-serif;
                "
                icon="el-icon-download"
              ></el-button>
            </el-tooltip>

            <el-tooltip
              class="item"
              effect="light"
              content="Give us your feedback."
              placement="top-start"
              v-model="tooltip_visible"
              :disabled="tooltip_disable"
              :manual="true"
            >
              <el-button
                class="feedback_button"
                @click="openFeedbackDialog"
                style="
                  box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
                  background-color: #5c92ff;
                  color: #fff;
                  font-weight: bolder;
                  font-family: 'Helvetica Neue', sans-serif;
                "
                icon="el-icon-message"
              ></el-button>
            </el-tooltip>

            <el-button
              class="tooltip_button"
              @click="show_tooltip"
              v-show="conclusion_text !== ''"
              style="
                box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
                background-color: #282cff;
                color: #fff;
                font-weight: bolder;
                font-family: 'Helvetica Neue', sans-serif;
              "
              icon="el-icon-question"
            ></el-button>
          </section>
          <section class="main-container">
            <section id="map-panel"></section>
            <section class="layout-left">
              <el-card class="future-topics-panel panel">
                <el-tooltip
                  class="item"
                  effect="light"
                  content="Future Research Directions Generated by DeepReport"
                  placement="bottom"
                  :manual="true"
                  v-model="tooltip_visible"
                  :disabled="tooltip_disable"
                >
                  <h2 class="title">
                    <i class="el-icon-present" style="margin-right: 5px"></i
                    >{{ $t('search').directions }}
                  </h2>
                </el-tooltip>
                <VuePerfectScrollbar
                  style="
                    height: calc(80%);
                    padding: 10px 5px;
                    border-radius: 10px;
                  "
                  v-loading="this.conclusion_text === ''"
                >
                  <!--<div id="diagram-map" @click="showSankeyDiagram"></div> -->
                  <article>
                    <p
                      class="future-research-info"
                      v-for="(item, index) in topics_ls"
                      :key="index"
                    >
                      <i
                        v-clipboard:copy="item"
                        class="iconfont el-icon-document-copy"
                        @click="copyResponse"
                        style="float: right; margin-left: 2px; margin-top: 5px"
                      ></i
                      >{{ item }}
                    </p>
                  </article>
                </VuePerfectScrollbar>
              </el-card>
              <el-card class="relation-panel panel">
                <el-tooltip
                  class="item"
                  effect="light"
                  placement="bottom"
                  v-model="tooltip_visible"
                  :disabled="tooltip_disable"
                  :manual="true"
                  style="margin: -10px 0 0 0"
                >
                  <div slot="content">
                    New Connections are potential relations we predict according
                    to the evolving concept graph.<br />
                    You can click the finger icon to see the machine generated
                    ideas with the current relations.
                  </div>
                  <h2 class="title">
                    <i class="el-icon-connection" style="margin-right: 5px"></i
                    >{{ $t('search').connections }}
                  </h2>
                </el-tooltip>

                <VuePerfectScrollbar
                  style="
                    height: calc(80%);
                    padding: 10px 5px;
                    border-radius: 10px;
                    width: 100%;
                  "
                  v-loading="this.conclusion_text === ''"
                >
                  <!--<div id="diagram-map" @click="showSankeyDiagram"></div> -->
                  <article>
                    <p
                      v-for="(row, index) in new_relation_table"
                      :key="index"
                    >
                      <el-popover
                        placement="right-end"
                        width="550"
                      >
                        <div
                          slot="reference"
                        >
                          <i
                            class="el-icon-star-on"
                            style="
                              cursor: pointer;
                              display: inline-block;
                              color: #409eff;
                              margin-left: -7px;
                            "
                          ></i>
                          <el-tag
                            size="medium"
                            class="new-relations-info"
                            style="
                              display: inline-block;
                              width: 316px;
                              text-align: justify;
                              background-color: rgba(198, 227, 255, 0.4);
                              color: #303133;
                              font-weight: 800;
                              margin: 5px 0 10px 5px;
                            "
                            >{{ row.source_name.slice(0, 22)
                            }}<i
                              class="el-icon-close"
                              style="margin: 0 5px 0 2px"
                            ></i>
                            {{ row.target_name.slice(0, 22) }}</el-tag
                          >
                        </div>
                      </el-popover>
                    </p>
                  </article>
                </VuePerfectScrollbar>
              </el-card>
            </section>
            <el-tooltip
              class="item"
              effect="light"
              content="Toolbox for manipulating the evolving concept graph for users to discover more information."
              placement="top"
              :manual="true"
              v-model="tooltip_visible"
              :disabled="tooltip_disable"
            >
              <section class="layout-middle">
                <el-progress
                  v-show="show_year_percentage"
                  :text-inside="true"
                  :stroke-width="20"
                  :percentage="year_percentage"
                  style="margin-bottom: 10px"
                  :format="year_format"
                ></el-progress>
                <el-card class="graph-panel panel">
                  <el-tooltip
                    class="item"
                    effect="light"
                    content="show labels of key nodes"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-info"
                      @click="refreshGraph_high_degree"
                    ></i>
                  </el-tooltip>
                  <el-tooltip
                    class="item"
                    effect="light"
                    content="refresh graph"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-refresh"
                      @click="refreshGraph_noText"
                    ></i>
                  </el-tooltip>
                  <el-tooltip
                    class="item"
                    content="open/close fisheye"
                    effect="light"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-search"
                      @click="operate_fisheye"
                    ></i>
                  </el-tooltip>
                  <el-tooltip
                    class="item"
                    effect="light"
                    content="show ancient graph"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-time"
                      @click="ancient_graph"
                    ></i>
                  </el-tooltip>
                  <el-tooltip
                    class="item"
                    effect="light"
                    content="nodes Analysis"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-data-analysis"
                      @click="anaNodes"
                    ></i>
                  </el-tooltip>
                  <el-tooltip
                    class="item"
                    effect="light"
                    content="show concept flow"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-grape"
                      @click="showTreeDiagram"
                    ></i>
                  </el-tooltip>
                  <el-tooltip
                    class="item"
                    effect="light"
                    content="download graph image"
                    placement="bottom"
                  >
                    <i
                      class="graph-icon el-icon-picture-outline"
                      @click="download_graph_image"
                    ></i>
                  </el-tooltip>
                  <el-dropdown @command="changeLayout">
                    <i class="graph-icon el-icon-magic-stick"></i>
                    <el-dropdown-menu slot="dropdown">
                      <el-dropdown-item command="circular"
                        >Circular Layout</el-dropdown-item
                      >
                      <el-dropdown-item command="concentric"
                        >Concentric Layout</el-dropdown-item
                      >
                      <el-dropdown-item command="grid"
                        >Grid Layout</el-dropdown-item
                      >
                      <el-dropdown-item command="force"
                        >Force Layout</el-dropdown-item
                      >
                      <el-dropdown-item command="radial"
                        >Radial Layout</el-dropdown-item
                      >
                      <el-dropdown-item command="mds"
                        >MDS Layout</el-dropdown-item
                      >
                      <el-dropdown-item command="fruchterman"
                        >Fruchterman Layout (beta)</el-dropdown-item
                      >
                    </el-dropdown-menu>
                  </el-dropdown>
                </el-card>
              </section>
            </el-tooltip>
            <section class="layout-right">
              <el-card class="button-panel panel">
                <el-tooltip
                  class="item"
                  effect="light"
                  content="Network Analysis provides the characteristics of the evolving concept graph."
                  placement="top"
                  :manual="true"
                  v-model="tooltip_visible"
                  :disabled="tooltip_disable"
                >
                  <h2 class="title" style="margin-top: -5px">
                    <i
                      class="el-icon-data-analysis"
                      style="margin-right: 5px"
                    ></i
                    >{{ $t('search').analysis }}
                  </h2>
                </el-tooltip>
                <VuePerfectScrollbar
                  style="height: calc(100% - 54px); margin-top: -7px"
                >
                  <!--<el-button
                    type="primary"
                    size="small"
                    plain
                    @click="run_shortest_path"
                    style="width: 48%"
                    >Shortest Path</el-button
                  > -->
                  <el-popover placement="right" width="400" trigger="click">
                    <div class="btn-group">
                      <el-button
                        v-for="(item, index) in btnList"
                        :key="index"
                        :class="[
                          classMap[item.color],
                          activeColor === item.color ? 'active-btn' : '',
                        ]"
                        style="
                          font-size: 14px;
                          padding: 5px;
                          margin: 5px;
                          border-radius: 5px;
                          cursor: pointer;
                        "
                        @click="handleSelectColor(item)"
                        v-show="item.type > 0"
                        >{{ item.type }} nodes - {{ item.text }}
                      </el-button>
                    </div>
                    <el-button
                      type="primary"
                      size="small"
                      plain
                      slot="reference"
                      style="width: 98%"
                      ><i class="el-icon-orange" style="margin-right: 10px"></i
                      >{{ $t('search').communityA }}</el-button
                    >
                    <el-button
                      type="primary"
                      size="small"
                      plain
                      slot="reference"
                      @click="anaNodes"
                      style="width: 98%"
                      ><i
                        class="el-icon-data-analysis"
                        style="margin-right: 10px"
                      ></i
                      >{{ $t('search').conceptA }}</el-button
                    >
                    <el-button
                      type="primary"
                      size="small"
                      plain
                      slot="reference"
                      @click="anaEdges"
                      style="width: 98%"
                      ><i
                        class="el-icon-pie-chart"
                        style="margin-right: 10px"
                      ></i
                      >{{ $t('search').connectionA }}</el-button
                    >
                  </el-popover>
                  <!--<span class="key-node"> Key Node: {{max_degree_node}}</span> -->
                </VuePerfectScrollbar>
              </el-card>
              <el-card class="discovery-panel panel">
                <el-tooltip
                  class="item"
                  effect="light"
                  content="Network Analysis provides the characteristics of the evolving concept graph."
                  :manual="true"
                  v-model="tooltip_visible"
                  :disabled="tooltip_disable"
                  placement="bottom-end"
                >
                  <div slot="content">
                    Knowledge Conclusion summarizes insights and opinions from
                    the related papers.<br />
                    Reliability Score: Deep Report comprehensively considers the
                    characteristics of each dimension of the papers it studies
                    and scores the generated summary.
                  </div>
                  <h2 class="title">
                    <i class="el-icon-notebook-2" style="margin-right: 5px"></i>
                    {{ $t('search').conclusion }}
                    <i
                      v-clipboard:copy="conclusion_text"
                      class="iconfont el-icon-document-copy"
                      @click="copyResponse"
                      style="float: right"
                    ></i>
                  </h2>
                </el-tooltip>
                <el-progress
                  :show-text="true"
                  :percentage="confidence"
                  :format="showPercentage"
                  style="margin: -5px 0 5px 10px; font-size: 10px"
                  :color="progressObj.color"
                ></el-progress>
                <VuePerfectScrollbar
                  style="height: calc(100% - 80px); border-radius: 10px"
                  v-loading="this.conclusion_text === ''"
                >
                  <article class="conclusion_sec" id="conclusion_sec">
                    {{ conclusion_text }}
                  </article>
                </VuePerfectScrollbar>
              </el-card>
              <!--
              <el-card class="sankey-panel panel">
                <el-tooltip
                  class="item"
                  effect="light"
                  content="Future Research Directions Generated by DeepReport"
                  placement="bottom"
                  :manual="true"
                  v-model="tooltip_visible"
                  :disabled="tooltip_disable"
                >
                  <h2 class="title">
                    <i class="el-icon-present" style="margin-right: 5px"></i
                    >Future Research Directions
                  </h2>
                </el-tooltip>
                <VuePerfectScrollbar
                  style="height: calc(100% - 72px); padding: 0 5px"
                  v-loading="this.conclusion_text === ''"
                >
                  <div id="diagram-map" @click="showSankeyDiagram"></div>
                  <div
                    v-for="(item, index) in topics_ls"
                    :key="index"
                    style="
                      margin-bottom: 15px;
                      padding: 5px 15px;
                      background-color: #e8f4ff;
                      border-radius: 7px;
                      box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
                      font-family: 'Helvetica Neue', sans-serif;
                      line-height: 22px;
                      word-spacing: 2px;
                    "
                  >
                    <i
                      v-clipboard:copy="item"
                      class="iconfont el-icon-document-copy"
                      @click="copyResponse"
                      style="float: right"
                    ></i
                    >{{ item }}
                  </div>
                </VuePerfectScrollbar>
              </el-card>
              -->
            </section>
          </section>

          <section class="paper-content-section" v-if="infoList.length">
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
                  ><span
                    class="author"
                    v-if="item.author && item.author.length"
                  >
                    {{ item.author.join(", ") }}
                  </span>
                </p>
                <span class="year" v-show="item.journal"
                  ><i class="el-icon-notebook-2"></i
                  >{{ " " + item.journal }}</span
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
              <p
                class="content"
                :id="item.paperID.toString()"
                style="color: #606266; font-size: small"
              >
                {{ item.abstract.slice(0, 800) + " ..." }}
              </p>
            </el-card>
          </section>
        </div>
      </el-main>
    </el-container>
    <el-dialog
      title="Sankey Diagram"
      :visible.sync="showSankeyDialog"
      @close="closeSankeyDiagram"
      width="780px"
    >
      <div id="dialog-map" style="width: 100%; height: 500px"></div>
    </el-dialog>

    <el-dialog
      title="Nodes Analysis"
      :visible.sync="showNodesDialog"
      @close="closeNodesDialog"
      width="780px"
    >
      <template>
        <el-table
          :data="
            graph_data.nodes.filter((data) => data.style.fill !== '#ECF6FF')
          "
          style="padding: 0"
          stripe
          :default-sort="{ prop: 'degree', order: 'descending' }"
          height="700"
        >
          <el-table-column label="Name" width="200">
            <template slot-scope="scope">
              <el-tag>{{ scope.row.name }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="degree" label="Degree" sortable width="100">
          </el-table-column>
          <el-table-column label="Degree Centrality" width="140">
            <template slot-scope="scope">
              {{ scope.row.degree_centrality.toString().slice(0, 7) }}
            </template>
          </el-table-column>
          <el-table-column label="Betweenness" width="120">
            <template slot-scope="scope">
              {{ scope.row.betweenness.toString().slice(0, 7) }}
            </template>
          </el-table-column>
          <el-table-column label="Clustering" width="100">
            <template slot-scope="scope">
              {{ scope.row.clustering.toString().slice(0, 7) }}
            </template>
          </el-table-column>

          <el-table-column label="Group" width="80">
            <template slot-scope="scope">
              <span
                :style="{
                  'background-color': scope.row.type,
                  width: '20px',
                  color: scope.row.type,
                }"
                >XX</span
              >
            </template>
          </el-table-column>
        </el-table>
      </template>
    </el-dialog>
    <el-dialog
      title="Edges Analysis"
      :visible.sync="showEdgesDialog"
      @close="closeEdgesDialog"
      width="780px"
    >
      <template>
        <el-table
          :data="graph_data.edges"
          style="padding: 0"
          stripe
          :default-sort="{ prop: 'year', order: 'descending' }"
          height="700"
        >
          <el-table-column label="Source" width="210">
            <template slot-scope="scope">
              <el-tag>{{ scope.row.source_name }}</el-tag>
            </template>
          </el-table-column>

          <el-table-column label="Target" width="220">
            <template slot-scope="scope">
              <el-tag>{{ scope.row.target_name }}</el-tag>
            </template>
          </el-table-column>

          <el-table-column label="Weight" sortable width="170">
            <template slot-scope="scope">
              {{ scope.row.weight.toString().slice(0, 7) }}
            </template>
          </el-table-column>

          <el-table-column prop="year" label="Year" sortable width="200">
          </el-table-column>
        </el-table>
      </template>
    </el-dialog>
    <el-dialog
      title="Feedback"
      :visible.sync="feedbackDialogVisible"
      width="30%"
      center
    >
      <div class="feedback-dialog-wrapper">
        <el-rate
          style="margin-bottom: 25px"
          v-model="feedbackRate"
          :colors="['#99A9BF', '#F7BA2A', '#FF9900']"
        >
        </el-rate>
        <el-input
          type="textarea"
          :autosize="{ minRows: 4, maxRows: 8 }"
          placeholder="Please enter your feedback"
          v-model="feedbackText"
        >
        </el-input>
      </div>

      <span slot="footer" class="dialog-footer">
        <el-button @click="feedbackDialogVisible = false">Cancel</el-button>
        <el-button type="primary" @click="submitFeedback">Submit</el-button>
      </span>
    </el-dialog>
    <el-dialog
      title="Concept Flow"
      :visible.sync="showSpanningTreeDialog"
      @close="closeTreeDiagram"
      width="60%"
    >
      <div class="dialog-buttons">
        <i class="el-icon-zoom-in" id="treeZoomIn" title="zoom in"></i>
        <i class="el-icon-zoom-out" id="treeZoomOut" title="zoom out"></i>
        <i
          class="el-icon-download"
          id="downloadTree"
          title="download concept flow"
        ></i>
      </div>
      <div id="tree-map" style="width: 100%; height: 600px"></div>
    </el-dialog>
  </div>
</template>
<script>
import VuePerfectScrollbar from "vue-perfect-scrollbar";
import G6 from "@antv/g6";
import * as echarts from "echarts";
// import Map from "@/components/Map";
// import NetworkMap from "@/components/NetworkMap";
// import FisheyeMap from "@/components/FisheyeMap";
// import BasicChart from "@/components/BasicChart";
// const axios = require("axios");
import {
  downloadFile,
  feedback,
  getConclusion,
  getHintList,
  getReport,
} from "@/api/api.js";
import Vue from "vue";
import img_quintuple from "@/assets/quintuple.png";
import img_acemap from "@/assets/acemap.png";
import img_deepreport from "@/assets/deepreport.png";

export default {
  name: "DashboardAdmin",
  data() {
    return {
      feedbackSubmitting: false,
      feedbackDialogVisible: false,
      feedbackRate: null,
      feedbackText: "",
      lowAuth: true,
      keywords: "",
      date: "",
      placeholder: "vaccine",
      userInputQuery: "",
      pathList: [],
      text: "",
      currentPath: null,
      lastNode: null,
      loading: false,
      textLoading: false,
      // G6图形相关变量
      // links: [],
      graph: null,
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
      activeColor: "",
      classMap: {
        "#065758": "c-065758",
        "#25767B": "c-25767B",
        "#44949E": "c-44949E",
        "#62B3C1": "c-62B3C1",
        "#81D2E4": "c-81D2E4",
        "#BCEDD8": "c-BCEDD8",
      },
      btnList: [
        { type: 0, color: "#065758", text: "", maxDegree: 0 },
        { type: 0, color: "#25767B", text: "", maxDegree: 0 },
        { type: 0, color: "#44949E", text: "", maxDegree: 0 },
        { type: 0, color: "#62B3C1", text: "", maxDegree: 0 },
        { type: 0, color: "#81D2E4", text: "", maxDegree: 0 },
        { type: 0, color: "#BCEDD8", text: "", maxDegree: 0 },
      ],
      conclusion_text: "",
      knowledge_text: "",
      topics_ls: [""],
      currentTargetName: "",
      currentSourceName: "",
      currentSourceContent: "",
      currentTargetContent: "",
      currentConcepts: "",
      isAgree: -1,
      currentRow: {
        index: -1,
        row: {},
      },
      confidence: 80,
      graph_data: { nodes: [], links: [] },
      new_relation_table: [],
      new_relation_table_status: [],
      activeIndex: -1,
      fieldList: [],
      percentage: 0,
      year_percentage: 0,
      show_year_percentage: false,
      timer: null,
      hint_ls: [
        { value: "the capacity of wireless network" },
        { value: "fairness of vaccine distribution" },
        { value: "Carbonate Rock" },
        { value: "Chinese Culture" },
        { value: "Artificial Intelligence" },
        { value: "Mental Health" },
        { value: "Donald Trump" },
        { value: "Metaverse" },
        { value: "AlphaFold" },
        { value: "Large Language Models" },
      ],
      sensitiveWords: ["aaa"],
      showSankeyDialog: false,
      showSpanningTreeDialog: false,
      showNodesDialog: false,
      showEdgesDialog: false,
      selectedEdge: {},
      selectedEdge_name: {},
      open_fisheye: false,
      chartOption: {},
      tooltip_visible: false,
      tooltip_disable: true,
      switchValue: false,
      max_degree_node: {},
      fileisLoading: false,
      // img
      img_quintuple,
      img_acemap,
      img_deepreport,
    };
  },
  components: {
    VuePerfectScrollbar,
  },
  mounted() {
    this.keywords = this.$route.query.q || "";
    this.lowAuth = Vue.$cookies.get("userLevel") < 1;
    //this.initMap();
    //this.initCharts();
    this.searchReport();
    const { data: hint_ls } = getHintList();
    if (hint_ls) {
      this.hint_ls = hint_ls;
    }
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
    language() {
      return this.$store.state.language || 'en'
    },
  },
  watch: {
    language() {
      this.getPathData();
    }
  },
  methods: {
    submitFeedback() {
      if (!this.feedbackRate || !this.feedbackText) {
        this.$message({
          message: "Please complete the feedback!",
          type: "warning",
        });
        return;
      }
      feedback({
        score: this.feedbackRate,
        text: this.feedbackText,
      })
        .then(() => {
          this.$notify({
            title: "Success",
            message: "Thank you for your feedback! idea.acemap.cn",
            type: "success",
          });
          this.feedbackRate = null;
          this.feedbackText = "";
          this.feedbackDialogVisible = false;
        })
        .catch(() => {
          this.$notify.error({
            title: "Error",
            message: "Please try again!",
          });
        });
    },
    initMap(graph_data) {
      const container = document.getElementById("map-panel");
      const width = container.scrollWidth;
      const height = container.scrollHeight || 500;
      let default_layout = "force";
      if (graph_data.nodes.length < 60) {
        default_layout = "circular";
      }
      if (this.graph) {
        if (default_layout === "force") {
          this.graph.updateLayout({
            type: "force",
            preventOverlap: true,
            linkDistance: 100,
          });
        }
        this.graph.data(this.graph_data);
        this.graph.render();
        return;
      }
      var lineDash = [4, 2, 1, 2];
      // plugins
      const tooltip = new G6.Tooltip({
        offsetX: 10,
        offsetY: 10,
        // v4.2.1 起支持配置 trigger，click 代表点击后出现 tooltip。默认为 mouseenter
        trigger: "click",
        // the types of items that allow the tooltip show up
        // 允许出现 tooltip 的 item 类型
        itemTypes: ["node", "edge"],
        // custom the tooltip's content
        // 自定义 tooltip 内容
        getContent: (e) => {
          const outDiv = document.createElement("div");
          outDiv.style.width = "fit-content";
          console.log("e.item", e.item, e.item.getModel());
          let innerHTML = "";
          const model = e.item.getModel();
          if (
            model.properties &&
            model.properties.paper_text &&
            model.properties.paper_text.length
          ) {
            const textList = model.properties.paper_text;
            let str = "";
            for (let i in textList) {
              str += `<li style="margin-bottom: 14px;max-width: 500px;overflow-wrap: break-word;"><h5 style="font-size: 15px;font-weight: 500; margin-bottom:8px; color: #123bb6;"><i class="el-icon-document" style="margin-right: 5px;"></i>${textList[i].title}</h5>
              <div><i class="el-icon-date" style="margin-right: 4px"></i>${textList[i].date}<i class="el-icon-link" style="margin-right: 5px; margin-left: 10px"></i><a style="color: #545454" target="_blank" href="${textList[i].url}">${textList[i].url}</a></div>
              </li>`;
              if (i < textList.length - 1) {
                str += `<hr style="background-color: #b3d8ff;height: 1px;border: none;margin: 14px 0;"/>`;
              }
            }
            innerHTML = `<ul style="max-height: 300px;overflow-y: auto;padding: 16px;">${str}</ul>`;
          } else {
            innerHTML = `<p>Not Applicable</p>`;
          }

          outDiv.style = {
            padding: "36px",
          };
          outDiv.innerHTML = innerHTML;
          return outDiv;
        },
      });
      G6.registerEdge(
        "line-dash",
        {
          afterDraw(cfg, group) {
            // get the first shape in the group, it is the edge's path here=
            const shape = group.get("children")[0];
            let index = 0;
            // Define the animation
            shape.animate(
              () => {
                index++;
                if (index > 20) {
                  index = 0;
                }
                const res = {
                  lineDash,
                  lineDashOffset: -index,
                };
                // returns the modified configurations here, lineDash and lineDashOffset here
                return res;
              },
              {
                repeat: true, // whether executes the animation repeatly
                duration: 5000, // the duration for executing once
              }
            );
          },
        },
        "square" // extend the built-in edge 'cubic'
      );
      const graph = new G6.Graph({
        container: "map-panel",
        width,
        height,
        plugins: [tooltip],
        layout: {
          type: default_layout,
          preventOverlap: true,
          linkDistance: 100,

          //type: "circular",
          //radius: 270,
          //ordering: "degree",

          //type: "concentric",
          //preventOverlap: true,
          //minNodeSpacing: 8,
        },
        modes: {
          default: [
            "drag-canvas",
            "activate-relations",
            "zoom-canvas",
            "drag-node",
          ],
        },
        defaultNode: {
          size: [10, 10],
          /* style for the keyShape */
          // style: {
          //   lineWidth: 1,
          //   fill: '#DEE9FF',
          //   stroke: '#5B8FF9',
          // },
        },
        defaultEdge: {
          /* style for the keyShape */
          style: {
            stroke: "#565656",
            lineAppendWidth: 2,
            lineWidth: 1,
            opacity: 0.3,
          },
        },
      });
      graph.data(graph_data);
      graph.render();
      graph.zoom(1.6, {
        x: width / 2,
        y: height / 2,
      });
      graph.getNodes().forEach((node) => {
        const model = node.getModel();
        node.update({ ...model, oriSize: model.size });
      });

      graph.on("canvas:click", () => {
        this.clear_graph_states();
        //this.refreshGraph_noText();
      });

      graph.on("node:click", function (e) {
        const node = e.item;
        const states = node.getStates();
        let clicked = true;
        const model = node.getModel();
        let size = 40;
        let labelText = model.label;
        states.forEach(function (state) {
          if (state === "click") {
            clicked = false;
            size = model.oriSize;
            labelText = model.oriLabel;
          }
        });
        graph.setItemState(node, "click", clicked);
        graph.updateItem(node, {
          size,
          label: labelText,
        });
        graph.layout();
      });

      graph.on("node:mouseenter", function (e) {
        const node = e.item;
        const model = node.getModel();
        graph.updateItem(node, {
          label: model.name,
        });
        //graph.layout();
      });

      /*graph.on("node:mouseleave", function (e) {
        const node = e.item;
        const model = node.getModel();
        // const state = node.getStates()
        // let style = {
        //   fill: model.type,
        //   opacity: 1,
        // }
        // if (!state.includes('click')) {
        //   style = {
        //     fill: model.type,
        //     opacity: 1,
        //     lineWidth: 1,
        //     shadowColor: 'transparent'
        //   }
        // }
        graph.updateItem(node, {
          label: "",
          style: {
            fill: model.type,
            opacity: 1,
            lineWidth: 1,
            shadowColor: "transparent",
          },
        });
        //graph.layout();
      });*/

      graph.on("edge:click", (e) => {
        const edge = e.item;
        const model = edge.getModel();
        if (model.mark === "highlight") {
          // console.log(model);
          graph.updateItem(edge, {
            style: {
              stroke: "#000000",
              lineWidth: 1,
              opacity: 0.8,
            },
          });
          this.selectedEdge = edge.getModel();
          //graph.layout();
        }
      });

      graph.on("edge:mouseenter", function (e) {
        const edge = e.item;
        graph.updateItem(edge, {
          style: {
            lineWidth: 5,
          },
        });
        //graph.layout();
      });

      graph.on("edge:mouseleave", function (e) {
        const edge = e.item;
        graph.updateItem(edge, {
          style: {
            lineWidth: 1,
          },
        });
        //graph.layout();
      });

      if (typeof window !== "undefined")
        window.onresize = () => {
          if (!graph || graph.get("destroyed")) return;
          if (!container || !container.scrollWidth || !container.scrollHeight)
            return;
          graph.changeSize(container.scrollWidth, container.scrollHeight);
        };
      this.graph = graph;
      this.refreshGraph_noText();
    },

    refreshGraph() {
      this.graph_data.nodes.forEach((node) => {
        if (node.label === "") {
          node.label = node.name;
        } else {
          node.label = "";
        }
        node.style.fill = node.type;
        node.style["opacity"] = 1;
      });
      this.graph.data(this.graph_data);
      this.graph.render();
    },

    refreshGraph_high_degree() {
      this.graph_data.nodes.forEach((node) => {
        if (node.degree > 5) {
          node.label = node.name;
        } else {
          node.label = "";
        }
        node.style.fill = node.type;
        node.style["opacity"] = 1;
      });
      this.graph.data(this.graph_data);
      this.graph.render();
    },

    refreshGraph_noText() {
      this.graph_data.nodes.forEach((node) => {
        node.label = "";
        node.style.fill = node.type;
        node.style["opacity"] = 1;
      });
      this.graph.data(this.graph_data);
      this.graph.render();
    },

    sparse_graph() {
      let sparse_graph_data = { nodes: this.graph_data.nodes };
      let edges_list = [];
      this.graph_data.edges.forEach((edge) => {
        if (edge.weight > 3 || edge.weight < 1) {
          edges_list.push(edge);
        }
      });
      sparse_graph_data["edges"] = edges_list;
      this.graph.data(sparse_graph_data);
      this.graph.render();
    },

    download_graph_image() {
      // this.graph.setTextWaterMarker(['Acemap DeepReport']);
      this.graph.downloadFullImage(this.keywords);
    },

    ancient_graph() {
      let ancient_graph_data = { nodes: this.graph_data.nodes };
      let edges_list = [];
      this.graph_data.edges.forEach((edge) => {
        if (edge.mark !== "highlight") {
          edges_list.push(edge);
        }
      });
      ancient_graph_data["edges"] = edges_list;
      this.graph.data(ancient_graph_data);
      this.graph.render();
    },

    handleSelectColor(item) {
      this.activeColor = item.color;
      this.graph_data.nodes.forEach((node) => {
        if (node.type !== item.color) {
          node.style.fill = "#ECF6FF";
          node.style["opacity"] = 0.3;
        } else {
          node.style.fill = node.type;
          console.log(node.style.fill);
          node.style["opacity"] = 1.0;
        }
        node.label = "";
      });
      this.graph.data(this.graph_data);
      this.graph.render();
      this.anaNodes();
    },

    changeLayout(layout_name) {
      //const container = document.getElementById("map-panel");
      //const width = container.scrollWidth;
      //const height = container.scrollHeight || 500;
      if (layout_name === "force") {
        this.graph.updateLayout({
          type: layout_name,
          linkDistance: 100,
          //collideStrength: 0.8,
          preventOverlap: true,
        });
      } else if (layout_name === "grid") {
        this.graph.updateLayout({
          type: layout_name,
          rows: 16,
          cols: 6,
          sortBy: "degree",
        });
      } else if (layout_name === "circular") {
        this.graph.updateLayout({
          type: layout_name,
          radius: 270,
          ordering: "degree",
        });
      } else if (layout_name === "radial") {
        this.graph.updateLayout({
          type: layout_name,
          preventOverlap: true,
        });
      } else if (layout_name === "concentric") {
        this.graph.updateLayout({
          type: layout_name,
          minNodeSpacing: 8,
          linkDistance: 10,
          // equidistant: true,
          preventOverlap: true,
        });
      } else if (layout_name === "mds") {
        this.graph.updateLayout({
          type: layout_name,
          linkDistance: 100,
          preventOverlap: true,
        });
      } else if (layout_name === "fruchterman") {
        this.graph.updateLayout({
          type: layout_name,
          gravity: 10,
          speed: 5,
          clustering: true,
        });
      } else {
        this.graph.updateLayout({
          type: layout_name,
        });
      }

      this.graph.data(this.graph_data);
      this.graph.render();
    },

    get_year_graph(year) {
      let ancient_graph_data = {};
      let edges_list = [];
      let nodes_list = [];
      let nodes_id_list = [];
      this.graph_data.edges.forEach((edge) => {
        if (edge.year <= year) {
          edges_list.push(edge);
          this.graph_data.nodes.forEach((node) => {
            if (node.id === edge.source && nodes_id_list.indexOf(node.id) < 0) {
              nodes_list.push(node);
              nodes_id_list.push(node.id);
            } else if (
              node.id === edge.target &&
              nodes_id_list.indexOf(node.id) < 0
            ) {
              nodes_list.push(node);
              nodes_id_list.push(node.id);
            }
          });
        }
      });
      ancient_graph_data["edges"] = edges_list;
      ancient_graph_data["nodes"] = nodes_list;
      this.graph.data(ancient_graph_data);
      this.graph.render();
    },

    year_format(percentage) {
      let year_ls = [
        2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024,
      ];
      return year_ls[Math.floor((percentage / 100) * (year_ls.length - 1))];
    },

    operate_fisheye() {
      if (this.open_fisheye) {
        this.open_fisheye = false;
        this.graph.removePlugin(this.fisheye);
        this.$notify.info({
          title: "info",
          message: "Fisheye is closed.",
        });
      } else {
        this.open_fisheye = true;
        this.fisheye = new G6.Fisheye({
          r: 100,
          d: 2.5,
          showLabel: true,
          delegateStyle: {
            fill: "#4ab4ff",
            lineDash: [5, 5],
            stroke: "#0090ff",
          },
        });
        this.graph.addPlugin(this.fisheye);
        this.fisheye.updateParams({
          showLabel: true,
        });
        this.$notify.info({
          title: "info",
          message: "You can use fisheye now.",
        });
      }
    },


    clear_graph_states() {
      this.graph.getNodes().forEach((node) => {
        this.graph.clearItemStates(node);
      });
      this.graph.getEdges().forEach((edge) => {
        this.graph.clearItemStates(edge);
      });
    },

    download_file() {
      this.fileisLoading = true;
      const keywords = this.keywordsFilter(this.keywords).oriWords;
      const switchValue = this.switchValue ? "informative" : "efficient";
      const param = this.date
        ? `keywords=${keywords}&limit=8&mode=${switchValue}&date=${this.date}`
        : `keywords=${keywords}&limit=8&mode=${switchValue}`;
      // 在这里调接口
      downloadFile(param)
        .then((res) => {
          console.log(res);
          let FileSaver = require("file-saver");
          let blob = new Blob([res.data], {
            type: "application/pdf;charset=utf-8",
          });
          FileSaver.saveAs(blob, this.keywords.replace(" ", "_") + ".pdf");
        })
        .catch((err) => {
          this.$notify.error({ title: "error", message: err });
          this.fileisLoading = false;
        })
        .finally(() => {
          this.fileisLoading = false;
        });
    },

    anaNodes() {
      this.showNodesDialog = true;
    },

    anaEdges() {
      this.showEdgesDialog = true;
    },

    initTree(spanningTree) {
      const container = document.getElementById("tree-map");
      if (this.treeGraph == null) {
        const treeGraph = new G6.TreeGraph({
          container: container,
          modes: {
            default: [
              {
                type: "collapse-expand",
                onChange: function onChange(item, collapsed) {
                  const data = item.getModel();
                  data.collapsed = collapsed;
                  return true;
                },
              },
              "drag-canvas",
              "zoom-canvas",
            ],
          },
          defaultNode: {
            size: 26,
            anchorPoints: [
              [0, 0.5],
              [1, 0.5],
            ],
            labelCfg: {
              // 修改节点label样式
              style: {
                fontSize: 22, // 字体大小
              },
            },
          },
          defaultEdge: {
            type: "cubic-horizontal",
          },
          layout: {
            type: "compactBox",
            direction: "LR",
            getId: function getId(d) {
              return d.id;
            },
            getHeight: function getHeight() {
              return 16;
            },
            getWidth: function getWidth() {
              return 16;
            },
            getVGap: function getVGap() {
              return 10;
            },
            getHGap: function getHGap() {
              return 100;
            },
          },
          fitView: "cc",
        });

        treeGraph.node(function (node) {
          return {
            label: node.info.name,
            labelCfg: {
              offset: 10,
              position:
                node.children && node.children.length > 0 ? "left" : "right",
            },
          };
        });
        // 监听点击放大事件
        document
          .getElementById("treeZoomIn")
          .addEventListener("click", function () {
            treeGraph.zoom(1.2);
          });

        // 监听点击缩小事件
        document
          .getElementById("treeZoomOut")
          .addEventListener("click", function () {
            treeGraph.zoom(0.8);
          });

        document
          .getElementById("downloadTree")
          .addEventListener("click", function () {
            treeGraph.downloadFullImage(spanningTree["name"] + " Concept Flow");
          });
        this.treeGraph = treeGraph;
        treeGraph.data(spanningTree);
        treeGraph.render();
        treeGraph.fitView();
      }
    },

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
      this.spanningTree = null;
      this.new_relation_table = [];
      this.new_relation_table_status = [];
      this.year_percentage = 0;
      this.open_fisheye = false;
      this.percentage = 0;
      this.confidence = 0;
      this.conclusion_text = "";
      this.topics_ls = [""];
      this.knowledge_text = "";
      this.currentConcepts = "";
      this.max_degree_node = {};
      this.btnList = [
        { type: 0, color: "#065758", text: "", maxDegree: 0 },
        { type: 0, color: "#25767B", text: "", maxDegree: 0 },
        { type: 0, color: "#44949E", text: "", maxDegree: 0 },
        { type: 0, color: "#62B3C1", text: "", maxDegree: 0 },
        { type: 0, color: "#81D2E4", text: "", maxDegree: 0 },
        { type: 0, color: "#BCEDD8", text: "", maxDegree: 0 },
      ];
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
      const hint_ls = this.hint_ls;
      var results =
        queryString && !this.lowAuth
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
          title: "warning",
          message: "Please input a query.",
          type: "warning",
        });
        return;
      }
      this.replaceRouter();
      this.resetData();
      this.keywords = this.keywords || this.placeholder;
      const keywords = this.keywordsFilter(this.keywords).oriWords;
      this.loading = true;
      const userLevel = Vue.$cookies.get("userLevel") || 1;
      const switchValue = this.switchValue ? "informative" : "efficient";
      const baseUrlMap = {
        'en': '/v1/get_report',
        'cn': '/v1/get_report_zh'
      }
      const param = this.date
        ? `${baseUrlMap[this.language]}?keywords=${keywords}&limit=8&user_level=${userLevel}&mode=${switchValue}&date=${this.date}`
        : `${baseUrlMap[this.language]}?keywords=${keywords}&limit=8&user_level=${userLevel}&mode=${switchValue}`;

      // 在这里调接口
      getReport(param)
        .then((res) => {
          // handle success
          console.log(res.data);
          this.links = res.data.graph2;
          this.infoList = res.data.paper_ls;
          this.fieldList = res.data.fields_ls.slice(0, 50);
          this.year_freq = res.data.year_freq;
          this.graph_data = res.data.graph;
          this.spanningTree = res.data.tree;
          this.initMap(this.graph_data);
          this.loading = false;
          this.textLoading = false;
          for (let i = 0; i < this.graph_data.edges.length; i++) {
            if (this.graph_data.edges[i].mark === "highlight") {
              let cur_edge_info = this.graph_data.edges[i];
              cur_edge_info["source_sentences"] =
                res.data.new_rel2paper_text[cur_edge_info["source_name"]];
              cur_edge_info["target_sentences"] =
                res.data.new_rel2paper_text[cur_edge_info["target_name"]];
              cur_edge_info["source_sentences"] = this.uniqueArray(
                cur_edge_info["source_sentences"]
              );
              cur_edge_info["target_sentences"] = this.uniqueArray(
                cur_edge_info["target_sentences"]
              );
              if (
                cur_edge_info["source_sentences"].length > 0 &&
                cur_edge_info["target_sentences"].length > 0
              ) {
                this.new_relation_table.push(cur_edge_info);
                this.new_relation_table_status.push(0);
              }
            }
          }
          this.btnList = [
            { type: 0, color: "#065758", text: "", maxDegree: 0 },
            { type: 0, color: "#25767B", text: "", maxDegree: 0 },
            { type: 0, color: "#44949E", text: "", maxDegree: 0 },
            { type: 0, color: "#62B3C1", text: "", maxDegree: 0 },
            { type: 0, color: "#81D2E4", text: "", maxDegree: 0 },
            { type: 0, color: "#BCEDD8", text: "", maxDegree: 0 },
          ];
          for (let i = 0; i < this.graph_data.nodes.length; i++) {
            for (let j = 0; j < this.btnList.length; j++) {
              if (
                this.btnList[j].color === this.graph_data.nodes[i].style.fill
              ) {
                this.btnList[j].type += 1;
                if (this.btnList[j].text.split(",").length < 3) {
                  if (
                    this.graph_data.nodes[i].degree > this.btnList[j].maxDegree
                  ) {
                    this.btnList[j].text = this.graph_data.nodes[i].name;
                    this.btnList[j].maxDegree = this.graph_data.nodes[i].degree;
                  }
                }
                break;
              }
            }
          }
          this.max_degree_node = this.graph_data.nodes.reduce(
            (max, current) => {
              return current.degree > max.degree ? current : max;
            },
            this.graph_data.nodes[0]
          ).name;
          this.refreshGraph_noText();
          this.getConclusion();
        })
        .catch((e) => {
          this.loading = false;
          this.percentage = 0;
          if (this.timer) {
            clearInterval(this.timer);
          }
          this.$notify({
            title: "warning",
            message: "Please change another query or join the waiting list.",
            type: "warning",
          });
          this.$router.push("/");
          console.log(e);
        });
    },

    getConclusion() {
      this.timer = setInterval(this.addPercentage, 300);
      this.keywords = this.keywords || this.placeholder;
      const keywords = this.keywordsFilter(this.keywords).oriWords;
      const switchValue = this.switchValue ? "informative" : "efficient";
      const userLevel = Vue.$cookies.get("userLevel") || 1;
      const param = this.date
        ? `keywords=${keywords}&limit=8&user_level=${userLevel}&mode=${switchValue}&date=${this.date}`
        : `keywords=${keywords}&limit=8&user_level=${userLevel}&mode=${switchValue}`;
      // 在这里调接口
      getConclusion(param)
        .then((res) => {
          // handle success
          this.percentage = 100;
          //const cur_raw_resp = JSON.parse(res.data.conclusion);
          const cur_raw_resp = this.fixAndParseJson(res.data.conclusion);
          this.conclusion_text = cur_raw_resp["conclusions"];
          this.topics_ls = cur_raw_resp["topics"];
          this.confidence = res.data.confidence || 80;
          this.percentage = 0;
          this.highlightString(this.conclusion_text, "conclusion_sec");
          if (this.timer) {
            clearInterval(this.timer);
          }
        })
        .catch((error) => {
          this.loading = false;
          this.percentage = 0;
          this.conclusion_text =
            "Please upgrade your user plan and join the waiting list. Knowledge Conclusion summarizes insights and opinions from the related papers.\n" +
            "Reliability Score: Deep Report comprehensively considers the characteristics of each dimension of the papers it studies and scores the generated summary.";
          this.confidence = 100;
          if (this.timer) {
            clearInterval(this.timer);
          }
          this.$notify({
            title: "error",
            message: error,
            type: "error",
          });
        });
    },

    copyResponse() {
      this.$notify({
        title: "Success",
        message: "Content Copied!",
        type: "success",
      });
    },


    changeLanguage(lang) {
      this.$i18n.locale = lang;
      this.$store.commit("SET_LANGUAGE", lang);
    },
    searchReport() {
      this.changeLanguage('en')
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
      return `${this.confidence}`;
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

    showSankeyDiagram() {
      this.showSankeyDialog = true;
      this.$nextTick(() => {
        const dialogMap = document.getElementById("dialog-map");
        const dialogChart = echarts.init(dialogMap);
        this.chartOption && dialogChart.setOption(this.chartOption);
      });
    },

    showTreeDiagram() {
      this.showSpanningTreeDialog = true;
      this.$nextTick(() => {
        if (this.treeGraph) {
          this.treeGraph.data(this.spanningTree);
          this.treeGraph.render();
          this.treeGraph.fitView();
          return;
        } else {
          this.initTree(this.spanningTree);
        }
      });
    },

    show_tooltip() {
      this.tooltip_disable = !this.tooltip_disable;
      this.tooltip_visible = !this.tooltip_visible;
    },

    openFeedbackDialog() {
      if (!Vue.$cookies.get("accessToken")) {
        // 如果没有登录态则跳转登录
        // this.$router.push("signin");
        this.$message({
          message: "Please log in first!",
          type: "warning",
        });
        return;
      }
      this.feedbackDialogVisible = true;
    },

    capitalized(stringx) {
      const capitalizedFirst = stringx[0].toUpperCase();
      const rest = stringx.slice(1);
      return capitalizedFirst + rest;
    },

    //highlight string according to the keywords and insert it into the html
    highlightString(text, elementID) {
      // Escape HTML in the original text to prevent XSS and quote issues
      const escapeHTML = str => str.replace(/[&<>'"]/g,
        tag => ({
          '&': '&amp;',
          '<': '&lt;',
          '>': '&gt;',
          "'": '&#39;',
          '"': '&quot;'
        }[tag] || tag));

      const escapedText = escapeHTML(text);
      const lower = escapedText.toLowerCase();
      let newString = escapedText;

      const colors = [
        "rgba(235, 245, 255, 0.2)",
        "rgba(198, 227, 255, 0.2)",
        "rgba(235, 245, 255, 0.2)",
        "rgba(198, 227, 255, 0.2)",
        "rgba(235, 245, 255, 0.2)",
        "rgba(198, 227, 255, 0.2)",
      ];

      // Split sentences while preserving the delimiter
      const sentences = newString.split(/(?<=\.)\s+/);

      let styledText = "";
      sentences.forEach((sentence, index) => {
        const color = colors[index % colors.length];
        styledText += `<span class="conclusion_sec" style="background-color: ${color}; padding: 5px 10px; display: inline-block; border-radius: 5px; line-height: 27px; font-weight: 400; word-spacing: 2.5px;">${sentence.trim()}</span>`;

        // Add space after sentence except the last one
        if (index < sentences.length - 1) {
          styledText += " ";
        }
      });

      // Process each field for highlighting
      this.fieldList.forEach(field => {
        const escapedField = escapeHTML(field);
        const lowerField = escapedField.toLowerCase();

        if (lower.includes(lowerField)) {
          // Use word boundaries to ensure whole word matching
          const regex = new RegExp(`\\b${escapedField.replace(/[-\/\\^$*+?.()|[\]{}]/g, '\\$&')}\\b`, 'gi');

          styledText = styledText.replace(
            regex,
            `<span style="border-radius: 3px; font-weight: bold; padding: 1px">$&</span>`
          );
        }
      });

      document.getElementById(elementID).innerHTML = styledText;
    },


    closeSankeyDiagram() {
      this.showSankeyDialog = false;
    },

    closeTreeDiagram() {
      this.showSpanningTreeDialog = false;
    },

    closeNodesDialog() {
      this.showNodesDialog = false;
    },

    closeEdgesDialog() {
      this.showEdgesDialog = false;
    },
    generatedText() {
      if (
        this.currentRow.index !== -1 &&
        this.currentSourceKnowledge &&
        this.currentTargetKnowledge
      ) {
        this.handleNewRel(this.currentRow.index, this.currentRow.row);
      }
    },

    switchFormatTooltip(value) {
      if (value === 1) {
        return "informative mode";
      } else {
        return "efficient mode";
      }
    },

    fixAndParseJson(jsonString) {
      // 检查 conclusions 和 topics 之间的逗号是否存在
      jsonString = jsonString.replace(
        /"conclusions":\s*("[^"]*")\s*"topics":/,
        '"conclusions": $1,\n    "topics":'
      );
      try {
        return JSON.parse(jsonString);
      } catch (error) {
        throw new Error("JSON 解析失败: " + error.message);
      }
    },

    flexColumnWidth() {
      // according to the content to set the width of the column; unit: px
      // fetch the width of the screen
      const screenWidth = document.body.clientWidth;
      return screenWidth / 3;
    },

    uniqueArray(arr) {
      return Array.from(new Set(arr));
    },
    // END
  },
};
</script>

<style lang="less">
.el-dialog {
  background: rgba(255, 255, 255, 0.95);
}
.el-table {
  background: rgba(255, 255, 255, 0.95);
}
.el-button--primary.is-plain {
  color: #262626;
  background: rgba(198, 227, 255, 0.2);
  border-color: rgba(228, 228, 228, 0.4);
  font-weight: 600;
}
.el-tooltip__popper.is-light {
  border: 1px solid #303133;
  background-color: #ecf5ff;
}
.result-page-container {
  .search-box {
    .el-input__inner {
      /* width: 920px; */
      height: 64px;
      background: #ffffff;
      box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
      //box-shadow: 0px 4px 4px rgba(0, 0, 0, 0.25);
      border-radius: 5px;
      font-size: 18px;
      border: none;
      padding-left: 48px;
      display: flex;
      justify-content: space-between;
    }
    .el-input__prefix {
      left: 16px;
      top: 2px;
      transition: all 0.3s;
      font-size: 24px;
      // color: #2F44FF;
      color: #2f44ff;
    }
    .search-input-box {
      width: 100%;
      font-family: "Helvetica Neue", sans-serif;
      word-spacing: 5px;
    }
  }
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
          font-size: 40px;
        }
      }
      &.success {
        .el-progress__text {
          color: rgb(33, 150, 83);
          font-size: 40px;
        }
      }
      &.error {
        .el-progress__text {
          color: rgb(235, 87, 87);
          font-size: 40px;
        }
      }
    }
  }
  .main-container {
    // .el-card {
    //   height: 100%;
    // }
    .el-card__body {
      height: 100%;
    }
    .g6-component-tooltip {
      z-index: 2004;
      padding: 0;
    }
  }
  .user-input-panel {
    .el-input.is-active .el-input__inner,
    .el-input__inner:focus {
      border-color: #2f44ff;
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
  .result-panel {
    padding: 10px 0;
    margin: auto;
    // width: 1440px;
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
      //margin-left: 18px;
      //font-family: "Source Sans Pro", "PingFang SC";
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
  .graph-icon {
    padding: 0 6.2px 0 6.4px;
    cursor: pointer;
  }
  .tool-list {
    text-align: right;
    padding-right: 48px;
    .iconfont {
      font-size: 24px;
      color: #1e1e1e;
      vertical-align: middle;
      cursor: pointer;
      // margin: 0 18px;
    }
    img {
      vertical-align: middle;
      margin-left: 18px;
      cursor: pointer;
    }
  }
  .paper-content-section {
    .active-card {
      background: #e8f4ff;
      font-weight: bold;
    }
    .title {
      font-weight: bold;
      font-size: 20px;
      line-height: 24px;
      color: #000000;
      // margin-bottom: 6px;
      //font-family: "Muli", sans-serif;
    }
    .content {
      //font-family: "Open Sans", sans-serif;
      font-size: 15px;
      line-height: 24px;
      color: #000000;
    }
    .year {
      font-size: 13px;
      line-height: 18px;
      color: #4a4a4a;
      margin-right: 20px;
      margin-top: 5px;
    }
    .author_prefix {
      font-size: 14px;
      line-height: 18px;
      color: #4a4a4a;
    }
    .author {
      font-size: 14px;
      line-height: 24px;
      color: #2f44ff;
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
  .main-container {
    margin-top: 10px;
    position: relative;
    height: calc(100vh - 210px);
    .layout-left,
    .layout-right {
      width: 395px;
      height: 100vh;
      position: absolute;
      top: 0;
    }
    .layout-left {
      left: 0;
      height: 100vh;
    }
    .layout-middle {
      width: 270px;
      position: absolute;
      height: 0;
      bottom: 0;
      top: auto;
      left: calc(50% - 150px);
    }
    .layout-right {
      right: 0;
    }
    .panel {
      background: #ffffff;
      box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.25);
      border-radius: 5px;
      margin-bottom: 10px;
      background: rgba(255, 255, 255, 0.1);
    }
    .title {
      font-weight: bold;
      font-size: 18px;
      line-height: 24px;
      color: #000000;
      // margin-bottom: 6px;
      font-family: "Helvetica Neue", sans-serif;
      margin-bottom: 16px;
    }
    .sup_text {
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 10px;
      font-weight: 600;
      vertical-align: top;
      top: -1px;
      margin: 0px 2px;
      min-width: 14px;
      height: 14px;
      border-radius: 3px;
      text-decoration-color: transparent;
      color: rgb(18, 59, 182);
      background: rgb(209, 219, 250);
      outline: transparent solid 1px;
    }
    .future-topics-panel {
      // height: 45vh; //calc(100% - 270px);
      // height: calc(60vh - 90px); 放到media中了
      padding-left: 0;
      padding-right: 0;
      box-sizing: border-box;
      .future-research-info {
        margin-bottom: 20px;
        padding: 8px 20px;
        border-radius: 7px;
        box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
        font-family: "Helvetica Neue", sans-serif;
        font-size: 14px;
        font-weight: 500;
        line-height: 22px;
        word-spacing: 2px;
        &:nth-child(even) {
          background: rgba(198, 227, 255, 40%);
        }
        &:nth-child(odd) {
          background: rgba(248, 251, 255, 40%);
        }
      }
      .new-relations-info {
      }
      //.content {
      //  padding: 5px 10px;
      //  line-height: 22px;
      //  margin-bottom: 2px;
      //  font-size: 13px;
      //  color: rgb(63 80 104);
      //  font-weight: 500;
      //  word-spacing: 1.5px;
      //  cursor: pointer;
      //  font-family: "Helvetica Neue", sans-serif;
      //  border-radius: 4px;
      //  &:nth-child(even) {
      //    background: rgba(198, 227, 255, 40%);
      //  }
      //  &:nth-child(odd) {
      //    background: #f8fbff;
      //  }
      //}
    }
    .relation-panel {
      // 放到media那边了
      // height: 35vh; //270px;
      // height: calc(41vh - 90px);
    }
    .edge-info {
      margin-bottom: 16px;
      word-break: break-all;
      .label {
        font-weight: 500;
        margin-right: 6px;
      }
    }
    .content {
      font-family: "Open Sans", sans-serif;
      font-size: 14px;
      line-height: 18px;
      color: #000000;
    }
    #map-panel {
      height: 100%;
    }
    .user-input-panel {
      display: flex;
      /* justify-items: center; */
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      .el-input {
        margin-right: 8px;
      }
      .iconfont {
        font-weight: 900;
        color: #2f44ff;
        font-size: 20px;
        cursor: pointer;
      }
    }
    .button-panel {
      // height: 15vh; //calc(50% - 220px);
      height: 170px;
      .el-button {
        margin: 0 5px 5px 0;
      }

      .key-node {
        font-weight: bold;
        color: #000000;
        border-radius: 5px;
        margin: 50px;
        padding: 10px;
        background-color: #ecf5ff;
        width: 800px;
      }
    }
    .discovery-panel {
      // height: 32vh; //calc(50% - 45px);
      //height: calc(60vh - 190px); 放到media中了
      .conclusion_sec {
        font-size: 15px;
        color: rgb(63 80 104);
        line-height: 27px;
        font-weight: 400;
        word-spacing: 2.5px;
        font-family: "Helvetica Neue", sans-serif;
        padding: 0 5px 0 5px;
      }
    }
    //.sankey-panel {
    //  // height: 31.5vh; //245px;
    //  //height: calc(41vh - 130px); 放到media中了
    //  font-size: 14px;
    //  line-height: 25px;
    //  font-family: "Helvetica Neue", sans-serif;
    //  #diagram-map {
    //    height: calc(100% - 52px);
    //    cursor: pointer;
    //    margin-top: -20px;
    //  }
    //}
  }
  .feedback-dialog-wrapper {
    font-size: medium;
    line-height: 25px;
    color: #989898;
    text-align: center;
  }
  .knowledge-dialog {
    font-size: medium;
    line-height: 25px;
    color: #989898;
    text-align: left;
    padding: 20px;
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

.btn-group {
  //'#065758',
  //'#25767B',
  //'#44949E',
  //'#62B3C1',
  //'#81D2E4',
  //'#BCEDD8',
  .c-065758 {
    color: #065758;
    border: 1px solid #065758;
    &.active-btn {
      background: #065758;
      color: #fff;
    }
  }
  .c-25767B {
    color: #25767b;
    border: 1px solid #25767b;
    &.active-btn {
      background: #25767b;
      color: #fff;
    }
  }
  .c-44949E {
    color: #44949e;
    border: 1px solid #44949e;
    &.active-btn {
      background: #44949e;
      color: #fff;
    }
  }
  .c-62B3C1 {
    color: #62b3c1;
    border: 1px solid #62b3c1;
    &.active-btn {
      background: #62b3c1;
      color: #fff;
    }
  }
  .c-81D2E4 {
    color: #81d2e4;
    border: 1px solid #81d2e4;
    &.active-btn {
      background: #81d2e4;
      color: #fff;
    }
  }
  .c-BCEDD8 {
    color: #bcedd8;
    border: 1px solid #bcedd8;
    &.active-btn {
      background: #bcedd8;
      color: #fff;
    }
  }
}

.img_text {
  display: flex;
  flex-wrap: wrap; /* 允许内容在需要时换行 */
  align-items: center; /* 垂直居中对齐 */
  gap: 20px; /* 图片和文本之间的间距 */
  padding: 20px; /* 整体内边距 */
  margin: 50px 50px 0 50px; /* 整体外边距 */
}

.ppt-textStyle {
  flex: 1 1 300px; /* 文本在宽度上至少300px，并且可以扩展 */
  max-width: 50%; /* 文本最大宽度为50% */
  font-size: 18px;
  line-height: 3rem;
  color: #333;
  font-weight: bold;
  font-family: "Helvetica Neue", "HelveticaNeue-Light", "Helvetica Neue",
    "sans-serif";
  word-spacing: 5px;
  padding: 1rem;
  margin-left: 2rem;
  text-align: left;
}

/deep/ .el-rate__icon {
  font-size: 25px;
}
.el-carousel__item h3 {
  color: #475669;
  font-size: 18px;
  opacity: 0.75;
  line-height: 200px;
  margin: 0;
}

.el-carousel__item:nth-child(2n) {
  background-color: #ecf6ff;
}

.el-carousel__item:nth-child(2n + 1) {
  background-color: #e9f3ff;
}

@media screen and (min-width: 1200px) {
  .result-page-container {
    .paper-content-section {
      margin-top: 65px;
    }
    .future-topics-panel {
      height: calc(58vh - 90px);
    }
    .relation-panel {
      // height: 35vh; //270px;
      height: calc(43vh - 90px);
    }
    .discovery-panel {
      height: calc(101vh - 355px);
    }
    //.sankey-panel {
    //  height: calc(41vh - 130px);
    //}
  }
}
@media screen and (max-width: 1200px) {
}
@media screen and (max-width: 992px) {
  .result-page-container {
    .search-box .el-button {
      font-size: 20px;
    }
    .layout-middle {
      display: none;
    }
    #map-panel {
      display: none;
    }
  }
}
@media screen and (max-width: 768px) {
  .result-page-container {
    .img_text {
      flex-direction: column; /* 在小屏幕上改为上下布局 */
      align-items: flex-start; /* 左对齐 */
      .ppt-textStyle {
        max-width: 100%; /* 在小屏幕上图片和文本占满宽度 */
      }
    }
    .main-container {
      height: auto;
      .layout-left,
      .layout-right {
        position: relative;
        width: 100%;
      }
      .layout-left {
        height: 86vh;
      }
      .layout-right {
        height: 76vh;
      }
    }
    .search-button-text {
      display: none;
    }
    .paper-content-section {
      margin-top: -20px;
    }
    .future-topics-panel {
      height: calc(45vh);
    }
    .relation-panel {
      height: calc(38vh);
    }
    .discovery-panel {
      height: calc(70vh);
    }
    .search-box .el-button {
      font-size: 17px;
    }
    .download_button {
      //display: none;
    }
    .switch_mode_button {
      display: none;
    }
    .feedback_button {
      display: none;
    }
    .tooltip_button {
      display: none;
    }
    .button-panel {
      display: none;
    }
    .el-carousel {
      display: none;
    }
    .try-button {
      display: none;
    }
  }
}
.dialog-buttons {
  position: absolute;
  right: 55px;
  top: 20px;
  font-size: 18px;
  cursor: pointer;

  i:first-child {
    margin-right: 10px;
  }
  i:last-child {
    margin-left: 10px;
  }
}

// 设置自定义绘图的样式
.canvas-content {
  width: 100%;
  height: 30rem;
  padding: 0.625rem;
  box-sizing: border-box;
  display: flex;
  justify-content: space-evenly;

  .left {
    width: 25%;
    .box {
      width: 100%;
      height: 11.25rem;
      background: #d7e1f5;
      color: #59658f;
      border-radius: 0.5rem;
      padding: 0.625rem;
      box-sizing: border-box;
      font-size: 0.75rem;
      display: flex;
      align-items: center;
      white-space: normal;
      word-wrap: break-word;
      word-break: break-word;
    }
    .box:last-child {
      margin-top: 1.375rem;
    }
  }

  .line {
    width: 5%;
    .item {
      width: 100%;
      height: 11.25rem;
      margin: 0 auto;
      display: flex;
      justify-content: center;
      align-items: center;
      .hr {
        svg {
          width: 2.6rem;
        }
      }
    }
    .item:last-child {
      margin-top: 1.375rem;
    }
  }

  .center {
    width: 17%;
    .key {
      width: 100%;
      height: 11.25rem;
      margin: 0 auto;
      display: flex;
      justify-content: center;
      align-items: center;

      span {
        width: 100%;
        // height: 1.375rem;
        background: #d7e1f5;
        color: #59658f;
        display: inline-block;
        padding: 0.6rem 0.625rem;
        border-radius: 0.5rem;
        white-space: normal;
        word-wrap: break-word;
        word-break: break-word;
      }
    }
    .key:last-child {
      margin-top: 1.375rem;
    }
  }

  .right {
    width: 57%;
    min-height: 23.95rem;
    background: #ebeef5;
    color: #24292f;
    border-radius: 0.5rem;
    text-align: left;
    display: flex;
    align-items: center;
    overflow: auto;
  }
}
.knowledgeText {
  width: 47.5rem;
  height: 23.95rem;
  padding: 0.94rem;
  white-space: normal;
  word-wrap: break-word;
  word-break: break-word;
}

.knowledgeSingleText {
  margin-top: 10px;
  padding: 0 5px 5px 5px;
  white-space: normal;
  word-wrap: break-word;
  word-break: break-word;
}
.fontSetting {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica,
    Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol" !important;
}
</style>
