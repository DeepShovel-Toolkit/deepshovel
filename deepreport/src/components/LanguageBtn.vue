<!-- eslint-disable vue/multi-word-component-names -->
<template>
  <div>
    <el-dropdown class="language-btn">
      <span class="el-dropdown-link">
        {{ language }}<i class="el-icon-arrow-down el-icon--right"></i>
      </span>
      <el-dropdown-menu slot="dropdown">
        <el-dropdown-item v-for="item in langList" :key="item.name" @click.native="handleChangeLanguage(item.name)">{{ item.lang }}</el-dropdown-item>
      </el-dropdown-menu>
    </el-dropdown>
  </div>
</template>
<script>
export default {
  data() {
    return {
      language: "en",
      langList: [
        {
          name: "en",
          lang: "English",
        },
        {
          name: "cn",
          lang: "简体中文",
        },
      ],
    };
  },
  mounted() {
    this.getLanguage(this.$store.state.language || "en");
    console.log("this.$store.state.language", this.$store.state.language, this.language);
  },
  methods: {
    handleChangeLanguage(lang) {
      this.getLanguage(lang);
      this.$i18n.locale = lang;
      // if (this.$i18n.locale === "en") {
      //   this.$i18n.locale = "cn";
      //   this.language = "简体中文";
      // } else {
      //   this.$i18n.locale = "en";
      //   this.language = "English";
      // }
      this.$store.commit("SET_LANGUAGE", this.$i18n.locale);
    },
    getLanguage(lang) {
        console.log('lang', lang)
      switch (lang) {
        case "cn":
          this.language = "简体中文";
          break;
        case "en":
          this.language = "English";
          break;
        case "de":
          this.language = "Deutsch";
          break;
        case "fr":
          this.language = "Français";
          break;
        case "es":
          this.language = "Español";
          break;
        case "pt":
          this.language = "Português";
          break;
        case "ru":
          this.language = "Русский";
          break;
        case "ar":
          this.language = "الانجليزية";
          break;
      }
    },
  },
};
</script>
<style lang="less">
.language-btn {
    color: #fff !important;
    font-size: 21px !important;
    font-weight: 700;
}
</style>