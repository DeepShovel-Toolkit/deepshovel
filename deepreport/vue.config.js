module.exports = {
  lintOnSave: false,
  devServer: {
    proxy: {
      //配置跨域
      "/api": {
        target: process.env.VUE_APP_BACKEND_URL || "http://localhost:3000", // Backend API URL
        changOrigin: true, //允许跨域
        pathRewrite: {
          "^/api": "",
        },
      },
    },
  },
};
