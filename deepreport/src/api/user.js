import request from "./request";
import Vue from "vue";
// 登录、获取验证码走 DDE-Scholar 的接口
const DDE_SCHOLAR_SIGN_IN_BASE_URL = "https://your-signin-domain.com";
// const DEEP_REPORT_DEV_SERVER = "http://your-dev-server:8172";

/* --------------- DDE_Scholar接口 --------------- */
// 用户登录
export const signInToAceMap = (form) => {
    return request.post("/api/v2/token/", form, {
        baseURL: DDE_SCHOLAR_SIGN_IN_BASE_URL,
    });
};

// 获取图片验证码
export const getVerication = (uuid) => {
    return request({
        url: `/api/v2/captcha/${uuid}`,
        method: "get",
        // 将responseType的默认json改为blob
        responseType: "blob",
        baseURL: DDE_SCHOLAR_SIGN_IN_BASE_URL,
    });
};
/* --------------- Deep-Report 接口 --------------- */

// 获取用户信息
export const getUserInfo = (accessToken, userId) => {
    return request({
        url: `/v1/users/profile`,
        method: "get",
        headers: {
            Authorization: `Bearer ${
        accessToken ? accessToken : Vue.$cookies.get("accessToken")
      }`,
            user_id: userId ? userId : Vue.$cookies.get("userID"),
        },
        // baseURL: DEEP_REPORT_DEV_SERVER,
    });
};

// 加入 waitinglist
export const joinWaitingList = () => {
    return request({
        url: `/v1/users/vip_waiting`,
        method: "post",
        headers: {
            Authorization: `Bearer ${Vue.$cookies.get("accessToken")}`,
        },
        // baseURL: DEEP_REPORT_DEV_SERVER,
    });
};

// 修改/首次添加区域或机构
export const editUserInfo = (params, accessToken) => {
    return request({
        url: `/v1/users/update`,
        method: "post",
        data: params,
        headers: {
            Authorization: `Bearer ${
        accessToken ? accessToken : Vue.$cookies.get("accessToken")
      }`,
        },
        // baseURL: DEEP_REPORT_DEV_SERVER,
    });
};