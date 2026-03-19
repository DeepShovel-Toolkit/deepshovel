<template>
  <div class="signin-button" @click="onSigninBtnClick">
    <i class="el-icon-user"></i>
     <span class="btnMsg-class" v-if="signedIn">{{ name }}</span>
     <span class="btnMsg-class" v-else>{{ $t('header').signIn }}</span>
  </div>
</template>
<script>
import Vue from "vue";
const axios = require("axios");
export default {
  name: "SignInBtn",
  data() {
    return {
      btnMsg: "Sign In",
      signedIn: false,
      name: "",
    };
  },
  computed: {
    username() {
      return this.$store.state.username;
    },
  },
  watch: {
    // 解决首次登录跳转异步问题
    username(nv) {
      if (nv || Vue.$cookies.get("userName")) {
        this.name = Vue.$cookies.get("userName") || nv
        this.signedIn = true;
      }
    },
  },
  mounted() {
    console.log('Vue.$cookies.get("userName")', Vue.$cookies.get("userName"),'test', this.username)
    this.name = Vue.$cookies.get("userName") || this.username
    if (this.name) {
      this.signedIn = true;
    }
  },
  created() {},
  methods: {
    onSigninBtnClick() {
      // const targetPath = this.signedIn ? "usercenter" : "signin";
      if (this.signedIn) {
        this.$router.push("usercenter");
      } else {
        window.location.href = `${process.env.VUE_APP_BASE_API}/v1/login`;
      }
      // this.$router.push(targetPath);
    },
  },
};
</script>
<style lang="less" scoped>
.signin-button {
  border-radius: 5px;
  padding: 0 15px;
  min-width: 75px;
  background: rgba(255, 255, 255, 0.3);
  text-align: center;
  line-height: 45px;
  font-size: 22px;
  font-weight: 600;
  color: antiquewhite;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  font-family: "Arial", sans-serif;
  cursor: pointer;
  display: flex;
  align-items: center;
  &:hover {
    background: #0090ff;
  }
}
.el-icon-user {
  flex: 1;
}
.btnMsg-class {
  flex: 0 0 auto;
}
@media screen and (max-width: 768px) {
  .signin-button {
    border-radius: 8px;
    padding: 5 10px;
    height: 32px;
    background: rgba(255, 255, 255, 0.3);
    text-align: center;
    line-height: 32px;
    font-size: 18px;
    font-weight: 600;
    color: antiquewhite;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
    padding: auto;
    cursor: pointer;
    &:hover {
      background: #0090ff;
    }
  }
}
</style>
