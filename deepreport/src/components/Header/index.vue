<!-- eslint-disable vue/multi-word-component-names -->
<template>
  <div class="header">
    <div class="layout-left">
      <Logo />
      <!-- <h1 class="title">Knowledge Graph</h1> -->
    </div>
    <div class="layout-right" >
      <SignInBtn></SignInBtn>
      <LanguageBtn style="margin-left: 12px" />
    </div>
  </div>
</template>
<script>
import Logo from "../Logo";
import SignInBtn from "../SignInBtn.vue";
import LanguageBtn from "../LanguageBtn.vue"
export default {
  components: {
    Logo,
    SignInBtn,
    LanguageBtn
  },
  computed: {
    username() {
      return this.$store.state.username
        ? this.$store.state.username
        : localStorage.getItem("username");
    },
  },

  data() {
    return {
      // 隐藏logo的route name
      logoHiddenRoutes: ["home"],
      // dark模式的route name
      darkStyleRoutes: ["home"],
      // 跳转至外部的route name
      alinkRoutes: ["about", "github", "endpoint"],
      userid: localStorage.getItem("userid"),
      // username:localStorage.getItem('username'),
      tabBar: [
        {
          value: "home",
          name: "Home",
        },
        {
          value: "endpoint",
          name: "SPARQL-Endpoint",
          href: "https://www.acekg.cn/sparql",
        },
        // {
        //     value: 'projects',
        //     name: 'Projects'
        // },
        {
          value: "svirql",
          name: "Svirql",
          child: ["query-search"],
        },
        {
          value: "downloads",
          name: "Downloads",
        },
        // {
        //     value: 'blogs',
        //     name: 'Blogs'
        // },
        {
          value: "mark",
          name: "HITL",
        },
        {
          value: "github",
          name: "Github",
          href: "https://github.com/davendw49/gakg",
        },
        {
          value: "about",
          name: "About Us",
          href: "https://www.acemap.info/",
        },
        {
          value: "signin",
          name: "Sign In",
        },
      ]
    };
  },
  mounted() {},
};
</script>
<style lang="less" scoped>
.header {
  height: 60px;
  background: linear-gradient(117.26deg, #1990ff -12.31%, #62a5ff 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0px 24px;
  color: #fff;
  z-index: 2;
  position: relative;

  .layout-right {
    display: flex;
    align-items: center;
  }
  .title {
    font-family: Source Han Sans SC;
    font-weight: 900;
    font-size: 28px;
    margin-left: 16px;
    vertical-align: bottom;
  }
  .link {
    margin-left: 36px;
    cursor: pointer;
  }
  .highlight {
    font-weight: 900;
  }
  .hidden-logo {
    visibility: hidden;
  }
  .link a,
  .router-link-active {
    color: inherit;
    text-decoration: none;
  }
}
.dark-style {
  color: #000;
  background: transparent;
}
.fb-newrightlogo {
  width: 80px;
}
@media screen and (min-width: 1200px) {
}
@media screen and (max-width: 1200px) {
}
@media screen and (max-width: 992px) {
}
@media screen and (max-width: 768px) {
  .header {
    padding: 15px 24px;
  }
}
@media screen and (max-width: 400px) {
  .header {
    height: 130px;
    display: block;
    text-align: center;
  }
  .layout-right {
    display: flex;
    align-items: center;
    justify-content: center;
    padding-top: 30px;
  }
}
</style>
