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
  <div id="app">
    <HeaderApp v-if="!hiddenHeaderRoute.includes($route.name)"></HeaderApp>
    <router-view />
    <FooterApp v-show="!hiddenfooter.includes($route.name)"></FooterApp>
  </div>
</template>
<script>
import FooterApp from "@/components/Footer";
import HeaderApp from "@/components/Header";
const USER_INFO_VUE_COOKIE_EXP_TIME = 60 * 60 * 24;
import {
  getUserInfo,
} from "@/api/user.js";
export default {
  name: "App",
  data() {
    return {
      hiddenfooter: [],
      hiddenHeaderRoute: ["Home", "signin", "usercenter"],
      accessToken: "",
    };
  },
  components: {
    HeaderApp,
    FooterApp,
  },
  mounted() {
    // 验证token
    const token = this.$cookies.get("accessToken");
    if (token) {
      return;
    }
    if (this.$route.query.token) {
      this.accessToken = this.$route.query.token;
      this.userId =  this.$route.query.user_id;
      this.signIn()
    }
  },
  methods: {
    // 点击登录按钮
    async signIn() {
      // token换取用户信息并判断是否需要补充信息
      const {
        data: { region: hasRegionInfo, username, level, user_id: userID },
      } = await getUserInfo(this.accessToken, this.userId);
      // if (this.accessToken && hasRegionInfo) {
        // 已有地区和机构字段的用户登录
        this.setAuthCookie(
          this.accessToken,
          username,
          level,
          userID
        );
        this.$store.commit('SET_NAME', username)
        this.$store.commit('SET_USER_LEVEL', level)
        this.$router.push("/");
      // }
      this.$notify({
        title: "Success",
        message:
          "Hello, " +
          username +
          ". You have successfully logged in.",
        type: "success",
      });
    },
     // 在 COOKIE 中储存登录态
    setAuthCookie(accessToken, username, level, userID) {
      this.$cookies.set(
        "accessToken",
        accessToken,
        USER_INFO_VUE_COOKIE_EXP_TIME
      );
      this.$cookies.set("userName", username, USER_INFO_VUE_COOKIE_EXP_TIME);
      this.$cookies.set("userLevel", level, USER_INFO_VUE_COOKIE_EXP_TIME);
      this.$cookies.set("userID", userID, USER_INFO_VUE_COOKIE_EXP_TIME);
    },
  },
};
</script>

<style lang="less">
#app {
  font-family: Arial;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
}

#nav {
  padding: 30px;
  a {
    font-weight: bold;
    color: #2c3e50;
    &.router-link-exact-active {
      color: #42b983;
    }
  }
}
html,
body,
div,
span,
applet,
object,
iframe,
h1,
h2,
h3,
h4,
h5,
h6,
p,
blockquote,
pre,
a,
abbr,
acronym,
address,
big,
cite,
code,
del,
dfn,
em,
img,
ins,
kbd,
q,
s,
samp,
small,
strike,
strong,
sub,
sup,
tt,
var,
b,
u,
i,
center,
dl,
dt,
dd,
ol,
ul,
li,
fieldset,
form,
label,
legend,
table,
caption,
tbody,
tfoot,
thead,
tr,
th,
td,
article,
aside,
canvas,
details,
embed,
figure,
figcaption,
footer,
header,
hgroup,
menu,
nav,
output,
ruby,
section,
summary,
time,
mark,
audio,
video {
  margin: 0;
  padding: 0;
  border: 0;
  font-size: 100%;
  font: inherit;
  vertical-align: baseline;
}
/* HTML5 display-role reset for older browsers */
article,
aside,
details,
figcaption,
figure,
footer,
header,
hgroup,
menu,
nav,
section {
  display: block;
}
body {
  line-height: 1;
}
ol,
ul {
  list-style: none;
}
blockquote,
q {
  quotes: none;
}
blockquote:before,
blockquote:after,
q:before,
q:after {
  content: "";
  content: none;
}
table {
  border-collapse: collapse;
  border-spacing: 0;
}
</style>
