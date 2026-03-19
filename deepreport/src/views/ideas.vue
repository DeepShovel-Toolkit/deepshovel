<template>
  <div class="dashboard-editor-container">
    <div class="search-container">
      <el-input
        v-model="search"
        size="mini"
        placeholder="search 🌟Ideas"
        style="width: 100%; max-width: 400px;"
      />
    </div>
    <div class="card-container">
      <el-card
        v-for="(item, index) in filteredData"
        :key="index"
        class="card"
      >
        <div class="card-header">
          <div class="tag-container">
            <el-tag size="medium">{{ item.keyword1 }}</el-tag>
            <el-tag size="medium">{{ item.keyword2 }}</el-tag>
          </div>
        </div>
        <div class="card-body">
          <p class="card-text">
            {{ item.knowledge }}
            <i
              v-clipboard:copy="item.knowledge"
              class="iconfont el-icon-document-copy"
              @click="copyResponse"
              style="cursor: pointer; color: rgb(45, 146, 255)"
            ></i>
          </p>
        </div>
        <div class="card-footer">
          <span class="like-count">{{ item.like }} 👍🏻</span>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script>
import { getIdeas } from "@/api/api";
export default {
  name: "ideas",
  data() {
    return {
      tableData: [],
      search: '',
    };
  },
  computed: {
    filteredData() {
      return this.tableData.filter(
        (data) =>
          !this.search || data.knowledge.toLowerCase().includes(this.search.toLowerCase())
      );
    },
  },
  mounted() {
    this.getTableData();
  },
  methods: {
    getTableData() {
      this.tableData = [];
      this.rawData = [];
      getIdeas()
        .then((res) => {
          const data = res.data.data;
          const regex = /(\d+\..+?)(?=\d+\.|\s*$)/gs;
          let newArr = [];
          for (let i in data) {
            newArr.push(data[i]);
          }
          for (let arrItem of newArr) {
            this.rawData = this.rawData.concat(arrItem);
          }
          for (let i = 0; i < this.rawData.length; i++) {
            this.rawData[i].keyword1 = this.rawData[i].keyword1 || "-";
            this.rawData[i].keyword2 = this.rawData[i].keyword2 || "-";
            this.rawData[i].like = this.rawData[i].like || 0;
            this.rawData[i].knowledge = this.rawData[i].idea.knowledge || "";

            let cur_matches = this.rawData[i].knowledge.match(regex);
            let split_text_arr = cur_matches.map((match) => match.trim());
            for (let j = 0; j < split_text_arr.length; j++) {
              this.tableData.push({
                keyword1: this.rawData[i].keyword1,
                keyword2: this.rawData[i].keyword2,
                like: this.rawData[i].like,
                knowledge: split_text_arr[j].slice(2),
              });
            }
          }
        })
        .catch((e) => {
          console.log(e);
        });
    },

    copyResponse() {
      this.$notify({
        title: "success",
        message: "Content Copied!",
        type: "success",
      });
    },
  },
};
</script>

<style scoped>
.dashboard-editor-container {
  padding: 20px;
}

.search-container {
  margin-bottom: 20px;
  display: flex;
  justify-content: center;
}

.card-container {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  justify-content: center;
}

.card {
  width: 300px;
  border-radius: 10px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  transition: transform 0.3s;
}

.card:hover {
  transform: translateY(-5px);
}

.card-header {
  padding: 10px;
  border-bottom: 1px solid #e0e0e0;
}

.tag-container {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.card-body {
  padding: 10px;
}

.card-text {
  font-size: 13px;
  line-height: 1.5;
  text-align: left;
}

.card-footer {
  padding: 10px;
  text-align: right;
  border-top: 1px solid #e0e0e0;
}

.like-count {
  font-size: 14px;
  color: #606266;
}
</style>