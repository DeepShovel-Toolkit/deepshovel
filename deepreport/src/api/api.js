import request from "./request";
import Vue from "vue";

export const downloadFile = (param) => {
    return request({
        url: `/v1/download_file?${param}`,
        method: "get",
        responseType: "arraybuffer",
        timeout: 1000 * 60 * 10,
    });
};

export const getReport = (param) => {
    return request({
        // url: `/v1/get_report?${param}`,
        url: `${param}`,
        method: "get",
        timeout: 1000 * 60 * 60,
        headers: {
            user_id: Vue.$cookies.get("userID"),
        },
    });
};

export const getConclusion = (param) => {
    return request({
        url: `/v1/get_conclusion?${param}`,
        method: "get",
        headers: {
            Authorization: `Bearer ${Vue.$cookies.get("accessToken")}`,
            user_id: Vue.$cookies.get("userID"),
        },
        timeout: 1000 * 60 * 60,
    });
};

export const getHintList = () => {
    return request({
        url: `/v1/select`,
        method: "get",
    });
};
export const getHomeInfo = () => {
    return request({
        url: `/v1/home`,
        method: "get",
    });
};

export const getIdeas = () => {
    return request({
        url: `/v1/generated_ideas`,
        method: "get",
        headers: {
            Authorization: `Bearer ${Vue.$cookies.get("accessToken")}`,
        },
    });
};