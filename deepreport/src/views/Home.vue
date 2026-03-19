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
<!-- eslint-disable vue/multi-word-component-names -->
<template>
  <div class="home-page-container">
    <div class="signinbtn-container">
      <SignInBtn></SignInBtn>
    </div>
    <div class="body-container">
      <!-- 搜索框 -->
      <section style="margin-left: -100px; margin-right: -100px">
        <h1 class="title">
          <el-row>
            <el-col :span="16">
              <img :src="logo" alt="" srcset="" width="80%" />
            </el-col>
          </el-row>

          <!-- <br />
          <span>Deep Report</span> -->
        </h1>
        <div class="search-box">
          <el-autocomplete
            :readonly="lowAuth"
            style="width: 100%"
            class="search-input"
            v-model="searchQuery"
            prefix-icon="el-icon-search"
            :fetch-suggestions="querySearch"
            :placeholder="
              lowAuth
                ? 'PLEASE SIGN IN to search or select demo queries'
                : 'ENGLISH ONLY: Enter keywords or phrases to find relevant researches'
            "
            @keyup.enter.native="searchPaper"
          ></el-autocomplete>
          <el-button @click="searchPaper" icon="el-icon-search" :loading="this.isLoading">
            Search
          </el-button>
        </div>
        <div class="search-recommend">
          <span class="recommend-title"
            >&nbsp;<i class="el-icon-thumb"></i>&nbsp;TRY:</span
          >
          <span
            class="recm-item"
            v-for="(item, index) in linkList"
            :key="index"
            @click="tipSearch(item)"
          >
            <span class="recommend-content">{{ item }}</span>
            <span v-show="index !== linkList.length - 1">|</span>
          </span>
        </div>
      </section>
      <section style="margin-left: -100px; margin-right: -100px">
        <div class="home-total">
          <div class="ht-item">
            <a href="https://new.acemap.info/" target="_blank">
              <img :src="metaDataSvg" alt="" />
              <div class="ht-item-sp">
                <span class="htis-big">{{ toThousands(metaTotal) }}</span>
                <span>Meta Data</span>
              </div>
            </a>
          </div>
          <div class="ht-item">
            <a href="https://new.acemap.info/fields" target="_blank">
              <img :src="conceptSvg" alt="" />
              <div class="ht-item-sp">
                <span class="htis-big">{{ toThousands(conceptTotal) }}</span>
                <span>Concepts</span>
              </div>
            </a>
          </div>

          <div class="ht-item">
            <a href="https://new.acemap.info/fields" target="_blank">
              <img :src="subjectSvg" alt="" />
              <div class="ht-item-sp">
                <span class="htis-big">{{ subjectTotal }}</span>
                <span>Subjects</span>
              </div>
            </a>
          </div>

          <div class="ht-item" v-loading="ideasTotal == 0">
            <img :src="ideaSvg" alt="" />
            <div class="ht-item-sp ideas" @click="goIdeas">
              <span class="htis-big" >{{ toThousands(ideasTotal) }}</span>
              <span>Ideas</span>
            </div>
          </div>
        </div>
      </section>
      <!-- List部分 -->
      <section style="margin: -5px -100px 20px" v-show="ideasTotal != 0">
        <el-row :gutter="24">
          <el-col :xs="24" :sm="24" :md="24" :lg="12" :xl="12">
            <el-card class="box-card search-tips">
              <div slot="header" class="clearfix" style="height: 30px">
                <span
                  style="
                    font-weight: lighter;
                    font-size: 20px;
                    margin-right: 20px;
                    font-family: 'Arial', sans-serif;
                  "
                  ><i class="el-icon-s-promotion"></i>&nbsp;Trends</span
                >
              </div>
              <div
                class="text item"
                v-for="(item, index) in hotFileds"
                :key="index"
              >
                <p class="trend_p" :key="index" @click="tipSearch(item)">
                  {{ item }}
                </p>
              </div>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="24" :md="24" :lg="12" :xl="12">
            <el-card class="box-card search-tips">
              <div slot="header" class="clearfix" style="height: 30px">
                <span
                  style="
                    font-weight: lighter;
                    font-size: 20px;
                    margin-right: 20px;
                    font-family: 'Arial', sans-serif;
                  "
                  ><i class="el-icon-s-opportunity"></i>&nbsp;Hot Concepts</span
                >
              </div>
              <div
                class="text item"
                v-for="(item, index) in hotConcepts"
                :key="index"
              >
                <p class="trend_p" :key="index" @click="tipSearch(item)">
                  {{ item }}
                </p>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </section>
    </div>
  </div>
</template>
<script>
import logo from "@/assets/Deepreport_idea_beta.svg";
import metaDataSvg from "@/assets/database-full.svg";
import conceptSvg from "@/assets/searchlist.svg";
import subjectSvg from "@/assets/subject.svg";
import ideaSvg from "@/assets/idea.svg";

import Vue from "vue";
import SignInBtn from "../components/SignInBtn.vue";
import { getHintList, getHomeInfo } from "@/api/api.js";

export default {
  data() {
    return {
      hotFileds: [],
      hotConcepts: [],
      searchQuery: "",
      cur_subject: "GeoScience",
      tipsList: {},
      pid: null,
      logo: logo,
      metaDataSvg: metaDataSvg,
      conceptSvg: conceptSvg,
      subjectSvg: subjectSvg,
      ideaSvg: ideaSvg,
      lowAuth: true,
      metaTotal: 264675127,
      conceptTotal: 676051,
      subjectTotal: 26,
      ideasTotal: 0,
      isLoading: false,
      trendList: {
        "COVID-19": [
          "clinical presentation of COVID19 in dementia patients",
          "antibodies and COVID-19",
          "How is the effectiveness of vaccines for covid-19",
          "How many variants does COVID-19 have?",
          "effective ways to prevent COVID-19",
        ],
        "Computer Science": [
          "the development of artificial intelligence in China",
          "natural language processing and pretrained model",
          "the development of computer vision",
          "the development of graph neural network",
          "current trends of computer graphics",
          "Is computer science considered science or engineering?",
          "interpretability of artificial intelligence",
          "bias and discrimination in artificial intelligence",
        ],
        //"Geography": ["assessment method of the sea turtle-nesting habitat of small reef islands", "What is the Impact of Urban Expansion on Plant Diversity Change in Karst Regions of Southwest China", "animal extinction and ways of preventing the human role in it", "How human activities contribute to climate change", "features and qualities of coastal erosion", "What is the impact of sea level rise on ecological infrastructure?", "impact of climate change on agrometeorological disasters and pests and diseases", "What cause short term sea level change in Cretaceous?", "geography and economic development", "assessment of climate sensitivity", "effect of ice loss on sea level rise"],
        GeoScience: [
          "assessment of climate sensitivity",
          "How human activities contribute to climate change",
          //"features and qualities of coastal erosion",
          "assessment method of the sea turtle-nesting habitat of small reef islands",
          //"differences in the influence of the tectonic setting of the earth on the formation of magma",
          //"Effect of the combination characteristics of rock structural plane on the stability of a rock-mass slope",
          //"Evolution of sedimentary rock formation of a rock association level",
          "What is the complete process of basin formation?",
          "Global distribution of carbonate",
          "Evolution of Archean continental crust",
          "Glacier mass change",
        ],
        Mathematics: [
          "Rationality of Rigid Quiver Grassmannians",
          "The Fundamental Group of a Noncommutative Space",
          "Numerical Analysis and Scientific Computing",
          "Topology and Differential Geometry",
          "Recent developments in the Navier-Stokes problem",
          "Recent developments in Riemann Hypothesis",
          "P versus NP problem and it approximation",
          "Birch and Swinnerton-Dyer conjecture",
          "Double phase anisotropic variational problem",
          "Complex network analysis of nonlinear time series",
        ],
        History: [
          "The Reign and Life of Queen Elizabeth",
          "When Music Mattered?",
          "Social Movements in America",
          "Governing the New Nation",
          "the domestic policy of the European Weimar Republic",
          "British Colonial Studies",
          "What changed after the October Revolution?",
          "The impact of maritime trade on world civilization.",
          "Capitalism in America",
          "China and the West: society and culture",
          "governance in ancient ",
          "The silk road",
        ],
        Psychology: [
          "Racism, bias, and discrimination",
          "Lesbian, gay, bisexual, transgender",
          "peer pressure on academic performance",
          "Personal perception and self-consciousness",
          "Does group polarization affect the minority?",
          "How does cognitivism differ from behaviorism?",
          "mental health of children",
          "psychology and criminology",
          "Positive psychology",
          "The suicide intervention",
        ],
        Economics: [
          "Volatility and the Cross-Section of Real Estate Equity Returns during pandemic",
          "the impact of globalization on income distribution in emerging economies",
          "Human Capital and China's Future Growth",
          "US Earnings Inequality",
          "the economic policy uncertainty",
          "globalization and unemployment",
          "the digital economy",
          "supply chain management",
        ],
        Sociology: [
          "Social networks addiction",
          "How do social networks influence educational processes",
          "Regional identity and regional change",
          "gender inequality in America",
          "abortion and abortion rights",
          "advancement of women in science",
          "spread of false news",
          "social media and marketing",
        ],
        Art: [
          "The Role of Cultural Identity in the Creation of Art",
          "Victorian Beauty Standards in Art",
          "Modern rock Music trend",
          "Surrealist Aesthetics",
          "eastern asian art",
          "modern aesthetics",
          "interaction design",
        ],
        Business: [
          "current trends in consumer behavior",
          "international trade trends in the USA",
          "next financial crisis",
          "The market growth for electric vehicles",
          "International business, further globalisation or backlash",
          "capitalism and multinational companies",
          "How blockchain and cryptocurrency can revolutionize business?",
          "global unemployment",
          "employee motivation",
        ],
        Physics: [
          "Global Nonlinear Stability of Large Dispersive Solutions to the Einstein Equations",
          "Optical Physics and Quantum Information Science",
          "Microfluidics and Microsystems",
          "The developments in quantum computers",
          "Big Bang (quantum) cosmology",
          "the space-time geometry behind the constant speed of light",
          "antiferromagnetic spintronic",
          "condensed matter physics and acoustics",
          "galaxy formation and evolution",
          "dark matter",
        ],
        "Political Science": [
          "Opportunities and challenges facing China's economic external circulation",
          "Chinese Communist Party Hierarchy",
          "Vietnam War Interests Aggregation",
          "Democracy and the public in the European Union",
          "Russia and NATO relationships",
          "The basics of the theoretical system of socialism with Chinese characteristics",
          "How politicians use social media?",
          "politics and diplomacy",
          "land system reformation",
          "rural revitalization",
        ],
        Philosophy: [
          "Cultural genesis and dynamics of culture",
          "dealistic understanding of existence",
          "research on Gadamer's philosophy",
          "Why is beauty associated with morality?",
          "self consciousness",
          "Philosophical anthropology",
          "Metaprobes, Metaphysical and Sketchy Philosophy",
          "Apocalypse and the ends of the world",
        ],
        Biology: [
          "Endangered Species Recovery",
          "CRISPR and Genetic Engineering",
          "gene modification and disease",
          "interactions between genes",
          "The effect of plant genome editing",
          "Evolution of Terrestrial plant ",
          "Human cDNA Clones",
          "aging, lifespan and metabolism",
        ],
        Medicine: [
          "Association between migraine and risk of ocular motor cranial nerve palsy",
          "Is medical research on animals ethical",
          "medical humanitarian missions in the developing world",
          "early detection of cancer",
          "treatment of Alzheimer's disease",
          "the role of vitamin D in the pathogenesis of allergic rhinitis",
          "intestinal flora correlates with chronic liver disease",
          "development of xenotransplantation",
          "neuronal regeneration",
          "tumor immunity and targeted therapy",
          "artificial intelligence in vaccine and drug design",
        ],
        "Materials Science": [
          "Interconversion of multiferroic domains and domain walls",
          "selective laser sintering",
          "topological insulators",
          "Electromagnetic wave absorbing material",
          "unleaded energy storage ceramics",
          "Preparation of composite structures of titanium dioxide nanotube arrays.",
          "Electromagnetic Wave Absorbing Material",
          "High-temperature superconductivity",
          "programmable matter",
          "Perovskite ferroelectric material",
        ],
        "Environmental Science": [
          "Why chemists can't quit palladium",
          "Generation and direct observation of a triplet arylnitrenium ion",
          "Remote Sensing and Geographic Information Systems",
          "Noise and Light Pollution",
          "microplastic impacts on ecosystem",
          "removal of refractory organic pollutants",
          "Atmospheric environmental capacity accounting and total pollutant control",
          "influence of hydrodynamics on nutrient cycling and algal growth in Taihu Lake",
          "What are the goals of environmental science studies?",
          "environmental science and sustainable development",
          "mercury pollution elimination",
          "micro plastic",
        ],
        Chemistry: [
          "Can electric fields drive chemistry for an aqueous microdroplet?",
          "How to make a fruitier, more floral chocolate",
          "Hydrophobic Effect Phenomenon",
          "Organic Chemical Reactivity Functioning",
          "Noncovalent interaction",
          "Nitrogen Heterocyclic Carbene catalysis",
          "Why do transition crystals (hybrid crystals) conduct electricity?",
          "What are the downstream products generated from coal?",
          "Photoelectrochemical biosensor",
          "axial chiral compounds",
          "organic chemistry and discovery",
          "colloid theory",
        ],
        Engineering: [
          "effects of thickness reduction in cold rolling process on the formability of sheet metals using ANFIS",
          "risk caused by the propagation of earthquake losses through the economy",
          "specifics of engineering materials",
          "The use of AI and machine learning in engineering",
          "Flexible surgical robot",
          "Insect like micro air vehicle",
          "the effect of stress release on the stability of excavation works",
          "effect of piston structural stiffness on dynamic performance",
          "heat transfer in low temperature",
          "Aerodynamics and Fluid Mechanics",
          "crowdsourcing in software engineering",
          "civil engineering ",
        ],
      },
      trendList2: [
        "Antibodies and COVID-19",
        "China and the West: society and culture",
        "Lesbian, gay, bisexual, transgender",
        "Globalization and Unemployment",
        "Electromagnetic wave absorbing material",
        "bias and discrimination in artificial intelligence",
        "Philosophical anthropology",
        "Aerodynamics and Fluid Mechanics",
        "Treatment of Alzheimer's disease",
      ],
      linkList: [
        "Large Language Models",
        "Artificial Intelligence",
        "Mental Health",
        "Carbonate Rock",
        "AlphaFold",
        "Metaverse",
      ],
      hint_ls: [
        { value: "the capacity of wireless network" },
        { value: "fairness of vaccine distribution" },
        { value: "Carbonate Rock" },
        { value: "Chinese Culture" },
        { value: "COVID-19 pandemic" },
        { value: "Artificial Intelligence" },
        { value: "Mental Health" },
        { value: "Donald Trump" },
        { value: "Metaverse" },
        { value: "AlphaFold" },
        { value: "Large Language Models"},
      ],
    };
  },
  components: { SignInBtn },
  computed: {
    userLevel() {
      return this.$store.state.userLevel;
    },
  },
  watch: {
    // 解决首次登录跳转异步问题
    userLevel(nv) {
      if (nv) {
        this.lowAuth = nv < 1
      }
    },
  },
  methods: {
    goIdeas() {
      this.$router.push("/ideas");
    },
    title_size(str) {
      return str.toLowerCase().replace(/(?:^|\s)\w/g, function (c) {
        return c.toUpperCase();
      });
    },

    getRandomArrayElements(arr, count) {
      let shuffled = arr.slice(0),
        i = arr.length,
        min = i - count,
        temp,
        index;
      while (i-- > min) {
        index = Math.floor((i + 1) * Math.random());
        temp = shuffled[index];
        shuffled[index] = shuffled[i];
        shuffled[i] = temp;
      }
      return shuffled.slice(min);
    },
    refreshTrends() {
      this.trendList2 = this.getRandomArrayElements(this.trendList2, 6);
    },
    refreshField() {
      this.homeInfoInit();
    },
    refreshConcept() {
      this.homeInfoInit();
    },

    searchPaper() {
      this.isLoading = true;
      // 判断是否为空
      const isTooShort = this.searchQuery.trim().length < 2;
      if (!this.searchQuery || isTooShort) {
        this.$notify({
          title: "warning",
          message: "Please input something",
          type: "warning",
        });
        this.isLoading = false;
        return;
      }

      // 判断是否为非英文且长度小于2个字符
      const isNonEnglish = !/^[a-zA-Z0-9\s.,!?-]*$/.test(this.searchQuery); // 匹配非英文字符
      if (isNonEnglish) {
        this.$notify({
          title: "warning",
          message: "ENGLISH ONLY",
          type: "warning",
        });
        this.isLoading = false;
        return;
      }

      // 构造查询参数
      let query = {
        q: this.searchQuery,
      };
      if (this.pid) {
        query.pid = this.pid;
      }

      // 跳转到搜索页面
      this.$router.push({
        name: "reportSearch",
        query,
      });
    },
    querySearch(queryString, cb) {
      var hint_ls = this.hint_ls;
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

    toThousands(num) {
      return (num || 0).toString().replace(/(\d)(?=(?:\d{3})+$)/g, "$1,");
    },

    tipSearch(value) {
      this.searchQuery = value;
      // this.pid = key;
      this.searchPaper();
    },
    async homeInfoInit() {
      const {
        data: { data: homeInfo },
      } = await getHomeInfo();
      console.log(homeInfo, "homeInfo");
      this.conceptTotal = 676051;
      this.metaTotal = 264675127; // 哈哈后台接口名字写错了莫名搞笑
      this.ideasTotal = +homeInfo.generated_ideas || 0;
      this.subjectTotal = 26;
      this.hotConcepts = homeInfo.hot_concepts
        .slice(0, 7)
        .map((item) => Object.keys(item)[0]);
      this.hotFileds = homeInfo.hot_field
        .slice(0, 7)
        .map((item) => Object.keys(item)[0]);
    },
  },
  mounted() {
    // 解决首次登录跳转异步问题
    console.log('userLevel', this.userLevel, Vue.$cookies.get("userLevel"), (!this.userLevel || this.userLevel < 1) && Vue.$cookies.get("userLevel") < 1)
    this.lowAuth = (!this.userLevel || this.userLevel < 1) && Vue.$cookies.get("userLevel") < 1;
    const { data: hint_ls } = getHintList();
    this.homeInfoInit();
    if (hint_ls) {
      this.hint_ls = hint_ls;
    }
  },
};
</script>

<style lang="less">
.home-page-container {
  height: 100%;
  width: 100%;

  .signinbtn-container {
    position: absolute;
    right: 20px;
    top: 20px;
  }

  .search-box .el-input__inner {
    /* width: 920px; */
    height: 64px;
    background: #ffffff;
    box-shadow: 0px 4px 4px rgba(0, 0, 0, 0.25);
    border-radius: 5px;
    font-size: 20px;
    word-spacing: 2px;
    border: none;
    padding-left: 48px;
  }
  .el-input__prefix {
    left: 16px;
    top: 2px;
    transition: all 0.3s;
    font-size: 24px;
    color: #2f44ff;
  }
  .el-card__header span {
    font-family: "Source Sans Pro", "PingFang SC", serif;
  }
  .el-card__header {
    padding: 15px 10px !important;
  }
  .el-card__body {
    padding: 15px 5px !important;
  }
}
</style>
<style lang="less" scoped>
.trend_p {
  padding: 5px 10px 5px 20px;
  margin: 8px 30px 8px 30px;
  color: #6b6b6b;
  cursor: pointer;
  border-radius: 5px;
  box-shadow: 0 0px 2px rgba(0, 0, 0, 0.25);
  font-weight: bold;
  font-family: "Arial", sans-serif;
  font-size: 14px;
  background: linear-gradient(59deg, #ffffff, #ecf5ff);
  &:hover {
    background: linear-gradient(59deg, #f0f6ff, #cae3ff);
  }
}

.home-page-container {
  background: linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.5),
      rgba(255, 255, 255, 0.5)
    ),
    linear-gradient(117.26deg, #58e1ff -12.31%, #0047ff 100%);
  padding: 5px 0;
  min-height: 100vh;
  box-sizing: border-box;
  font-family: "Source Sans Pro", "PingFang SC", serif;
  .title {
    font-family: "Source Sans Pro", "PingFang SC", serif;
    font-weight: 900;
    font-size: 54px;
    line-height: 56px;
    color: #2f44ff;
    text-align: left;
    margin-bottom: 24px;
  }
  .body-container {
    margin: auto;
    width: 50%;
    // min-width: 600px;
  }
  .search-box {
    display: flex;
    align-items: center;
    .el-button {
      height: 64px;
      background: #c6e3ff;
      border-radius: 4px;
      border: none;
      margin-left: 18px;
      font-weight: bold;
      font-size: 24px;
      box-shadow: 0 0 5px rgba(0, 0, 0, 0.25);
      background-color: #0090ff;
      color: #fff;
      font-weight: bolder;
      font-family: "Helvetica Neue", sans-serif;
    }
  }
  .search-recommend {
    text-align: left;
    margin-top: 12px;
    .recommend-title {
      font-family: "Source Sans Pro", "PingFang SC";
      font-weight: bold;
      font-size: 16px;
      color: #212322;
    }
    .recommend-content {
      display: inline-block;
      margin: 0 8px;
      font-weight: bold;
      font-family: "Arial", sans-serif;
      cursor: pointer;
      &:hover {
        text-decoration: underline;
      }
    }
  }
  .home-total {
    width: 100%;
    // padding: 32px;
    // background: #ffffff;
    // box-shadow: 0px 4px 4px rgba(0, 0, 0, 0.25);
    border-radius: 5px;
    //margin: 30px auto 0;
    margin-top: 20px;
    margin-bottom: 0px;
    /* padding: 0 10px 0 50px; */
    display: flex;
    flex-wrap: wrap;
    align-content: space-between;
    justify-content: center;
    background-color: #ffffff;
    box-shadow: 0px 4px 4px rgba(0, 0, 0, 0.25);
    padding: 15px 0;
    :hover {
      font-size: 16px;
      font-weight: bold;
      color: #0090ff;
    }
  }
  .home-total span {
    display: inline-block;
  }
  .ht-item {
    width: 22.5%;
    text-align: center;
    background: linear-gradient(59deg, #f0f6ff, #cae3ff);
    padding-top: 5px;
    padding-bottom: 8px;
    border-radius: 10px;
    margin-left: 5px;
    margin-right: 5px;
    font-family: "Arial", sans-serif;
  }
  .ht-item img {
    width: 60px;
    // -webkit-filter: drop-shadow(3000px 0 0 #0090ff);
    // filter: drop-shadow(3000px 0 0 #0090ff);
    // transform: translate(-3000px);
  }
  .ht-item-sp {
    display: block;
    margin-top: 4px;
  }
  .ht-item-sp span {
    font-size: 16px;
    font-weight: 300 !important;
    display: inline-block;
    width: 100%;
    color: #2c3e50;
  }
  .htis-big {
    font-weight: 900 !important;
    font-size: 22px !important;
    margin-bottom: 4px;
  }
  .search-tips {
    text-align: left;
    margin-top: 30px;
    padding: 12px;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
    border-radius: 5px;
    font-family: Source Han Sans SC;
    font-weight: normal;
    font-size: 16px;
    line-height: 23px;
    color: #000000;
    overflow: hidden;
    h3 {
      font-family: "Source Sans Pro", "PingFang SC";
      font-weight: bold;
      font-size: 20px;
      line-height: 32px;
      color: #212322;
      margin-top: 0;
    }
    .long-tips {
      text-indent: 2em;
    }
    .tips-list {
      font-size: 14px;
      font-family: Source Han Sans SC;
      display: grid;
      grid-template-columns: 48% 48%;
      grid-column-gap: 4%;
    }
    .tips-list li {
      line-height: 32px;
    }

    .tip-item {
      width: 100%;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      display: inline-block;
      vertical-align: bottom;
    }
    .tip-item:hover {
      cursor: pointer;
      text-decoration: underline;
    }
  }
}
@media screen and (min-width: 1200px) {
}
@media screen and (max-width: 1200px) {
}
@media screen and (max-width: 992px) {
  .home-page-container {
    .search-box .el-button {
      font-size: 20px;
    }
  }
}
@media screen and (max-width: 768px) {
  .search-recommend {
    font-size: 10px;
  }
  .home-page-container {
    .search-box .el-button {
      font-size: 17px;
    }
    padding: 40px 50px;
  }
  .home-total {
    display: none !important;
  }
}
.ideas:hover {
  cursor: pointer;
}
</style>
