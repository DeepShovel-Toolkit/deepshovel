<!-- eslint-disable vue/multi-word-component-names -->
<template>
  <footer class="website-footer">
    <p>
      © Copyright 2015-2025 Acemap, Inc. Shanghai Jiao Tong University &verbar;
      <span class="about_text" @click="toPage('/about')"> About Us </span>
      &verbar;
      <span class="about_text" @click="toPage('/terms')"> Terms of Use </span>
      &verbar;
      <span class="about_text" @click="toPage('/contact')"> Contact Us </span>
    </p>
  </footer>
</template>
<script>
export default {
  data() {
    return {};
  },
  methods: {
    toPage(page_path) {
      document.body.scrollTop = document.documentElement.scrollTop = 0;
      this.$router.push({ path: page_path });
    },
  },
};
</script>
<style lang="less">
.website-footer {
  background: linear-gradient(117.26deg, #58e1ff -12.31%, #0047ff 100%);
  width: 100%;
  text-align: center;
  font-family: "Helvetica Neue", sans-serif;
  font-style: normal;
  font-size: 14px;
  line-height: 60px;
  text-align: center;
  font-weight: 400;
  color: #ecf5ff;
  word-spacing: 1.3px;
  .footer-box {
    width: 100%;
    height: 64px;
    background: rgba(255, 255, 255, 0.42);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 8px;
  }
  .powerby {
    font-weight: 900;
    margin-right: 16px;
  }
  .cu-span {
    font-size: 12px;
    font-weight: bold;
    margin-left: 10px;
  }
  .about_text {
    cursor: pointer;
    color: #ecf5ff;
    text-decoration: #fff;
    font-weight: bolder;
    &:hover {
      text-decoration: underline;
    }
  }
}
@media screen and (max-width: 768px) {
  .website-footer {
    font-size: 10px;
    line-height: 30px;
  }
}
</style>
