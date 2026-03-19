<template>
  <div>
    <router-link :to="{ name: 'Home' }">
      <img :src="logo" alt="logo"/>
      <img class="title" :src="title" />
      <!-- <img src="./logo.svg" alt="deep report"> -->
    </router-link>
  </div>
</template>
<script>
import logo from "@/assets/logoWhite.svg";
import title from "@/assets/logoText_idea.svg";
export default {
  props: {
    color: {
      type: String,
      default: "#fff",
    },
  },
  data() {
    return {
      logo,
      title,
    };
  },
};
</script>
<style lang="less" scoped>
a {
  text-decoration: none;
}
.title {
  margin-left: 16px;
  vertical-align: bottom;
}
</style>
