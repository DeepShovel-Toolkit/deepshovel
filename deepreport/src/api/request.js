import axios from "axios";
import { Message } from "element-ui";
import qs from "qs";
// import { getToken } from '@/utils/auth'

// create an axios instance
const service = axios.create({
  baseURL: process.env.VUE_APP_BASE_API, // url = base url + request url
  // withCredentials: true, // send cookies when cross-domain requests
  timeout: 50000, // request timeout
  headers: {
    Accept: "*/*",
    "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
  },
  transformRequest: [
    function (data, headers) {
      // 对 data 进行任意转换处理
      if (
        headers["Content-Type"] ===
        "application/x-www-form-urlencoded;charset=utf-8"
      ) {
        return qs.stringify(data);
      } else {
        return data;
      }
    },
  ],
});

// request interceptor
service.interceptors.request.use(
  (config) => {
    // do something before request is sent
    // if (getToken()) {
    //   // let each request carry token
    //   // ['X-Token'] is a custom headers key
    //   // please modify it according to the actual situation
    //   config.headers['Authorization'] = getToken()
    // }
    return config;
  },
  (error) => {
    // do something with request error
    console.log(error); // for debug
    return Promise.reject(error);
  }
);

// response interceptor
service.interceptors.response.use(
  /**
   * If you want to get http information such as headers or status
   * Please return  response => response
   */

  /**
   * Determine the request status by custom code
   * Here is just an example
   * You can also judge the status by HTTP Status Code
   */
  (response) => {
    console.log("responese data", response);
    if (process.server && !response.data.success) {
      console.log("报错API:" + response.config.url);
      console.log("报错id:" + response.config.data);
    }
    // 注意，和deepdive request不同
    return response;
  },
  (error) => {
    if (process.server) {
      console.log(["Server-side API Error", error.config, error.response]);
    }
    let message = "";
    const url = error.response ? error.response.config.url : "";
    const noErrorApiList = ["/privilege/dde-deepdive/"];
    const hasNoErrorApi = noErrorApiList.find((i) => url.includes(i));
    // console.log('error', error.response.config.url)
    if (!hasNoErrorApi) {
      // const status = error.response.status
      message =
        error.response.data.detail ||
        "Some unknown errors occurs <br> We will fix them as soon as possible";
      // if (status === 403 || status === 401 || status === 404 || status === 400 || status === 409) {
      //     message = error.response.data.detail || 'Some unknown errors occurs <br> We will fix them as soon as possible'
      // } else {
      //     message = 'Some unknown errors occurs <br> We will fix them as soon as possible'
      // }
      Message({
        message: message,
        type: "error",
        duration: 5 * 1000,
      });
    }
    return Promise.reject(error);
  }
);

export default service;
