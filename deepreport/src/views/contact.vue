<!-- eslint-disable vue/multi-word-component-names -->
<template>
  <div class="main">
    <div class="content">
      <div class="header">
        <h2 class="title">Acemap</h2>
        <p class="titleInfo">
          Acemap containing 260 million papers and 95 million scholars, is a
          mapmatic academic system that fully discovered the connection evolving
          feature among researchers, papers, and topics in scholarly scholarly
          data.
        </p>
      </div>
      <div class="detail">
        <div class="basicInfo">
          <div class="contactInfo">
            <div class="iconBg">
              <i class="el-icon-location"></i>
            </div>
            <div class="info">
              <span class="infoTitle">Location</span>
              <br />
              <span>SEIEE 1-432</span>
              <br />
              <span>Department of Computer Science and Engineering</span>
              <br />
              <span> Shanghai Jiao Tong University</span>
              <br />
              <span> 800 Dongchuan Road,</span>
              <br />
              <span> Shanghai, 200240, P.R.China</span>
              <br />
              <span> E-mail: yixu98@sjtu.edu.cn</span>
            </div>
          </div>
          <div class="contactInfo">
            <div class="iconBg">
              <i class="el-icon-user-solid"></i>
            </div>
            <div class="info">
              <span class="infoTitle">Acknowledgement</span>
              <br />
              <span>
                Backend Engineers:<br /><br /> &nbsp;&nbsp;
                <i class="el-icon-user-solid">Pandong Ma</i> &nbsp;&nbsp; | &nbsp;&nbsp;
                <i class="el-icon-user-solid">Shengling Zhu</i> &nbsp;&nbsp; | &nbsp;&nbsp;
                <i class="el-icon-user-solid">Mengqiang Ren</i>
              </span>
              <br />
              <span>
                Frontend Engineers:<br /><br /> &nbsp;&nbsp;
                <i class="el-icon-user-solid">Jia Guo</i> &nbsp;&nbsp; | &nbsp;&nbsp;
                <i class="el-icon-user-solid">Ai Li</i>
              </span>
              <br />
              <span>
                Data Engineers:<br /><br /> &nbsp;&nbsp;
                <i class="el-icon-user-solid">Tao Shi</i> &nbsp;&nbsp; | &nbsp;&nbsp;
                <i class="el-icon-user-solid">Zhiwei Yin</i>
              </span>


              <br />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
<style scoped>
.main {
  padding-bottom: 100px;
  width: 100%;
  min-height: calc(100vh - 120px);
}
.content {
  margin-top: 86px;
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}
.header {
  border-bottom: 1px solid #979797;
  padding-bottom: 44px;
  margin-bottom: 44px;
  padding-left: 30px;
  padding-right: 30px;
  width: 80%;
  display: flex;
  flex-direction: column;
  align-items: left;
}
.title {
  font-size: 30px;
  font-family: Roboto-Black, Roboto;
  font-weight: 900;
  color: #545454;
  line-height: 57px;
}
.titleInfo {
  font-size: 20px;
  font-family: Roboto-Black, Roboto;
  font-weight: 400;
  color: #545454;
  line-height: 57px;
  text-align: left;
}
.detail {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  width: 80%;
}
.basicInfo {
  display: flex;
  flex-direction: column;
  width: 100%;
}
.contactInfo {
  display: flex;
  flex-direction: row;
  margin-bottom: 28px;
}
.iconBg {
  width: 62px;
  min-width: 62px;
  height: 62px;
  background: #d8d8d8;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 24px;
  font-size: 26px;
}
.info {
  display: flex;
  flex-direction: column;
  text-align: left;
}
.infoTitle {
  color: #4759c5;
  font-family: Roboto Bold Italic;
  font-weight: 700;
  font-style: italic;
}
</style>
<script>
</script>
