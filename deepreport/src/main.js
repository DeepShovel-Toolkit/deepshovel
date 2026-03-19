/*
 * Copyright (C) 2025 Deep Report Contributors
 * 
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Affero General Public License as published
 * by the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 * 
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU Affero General Public License for more details.
 * 
 * You should have received a copy of the GNU Affero General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 * 
 * Academic References:
 * @inproceedings{xu2023exploring, 
 *    title={Exploring and Verbalizing Academic Ideas by Concept Co-occurrence}, 
 *    author={Xu, Yi and Sheng, Shuqian and Xue, Bo and Fu, Luoyi and Wang, Xinbing and Zhou, Chenghu}, 
 *    booktitle={Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (ACL)}, 
 *    year={2023 } 
 * } 
 * 
 * @inproceedings{xu2025deepreport, 
 *    title={DeepReport: An AI-assisted Idea Generation System for Scientific Research}, 
 *    author={Xu, Yi and Fu, Luoyi and Sheng, Shuqian and Xue, Bo and Ding, Jiaxin and Zhou, Lei and Wang, Xinbing and Zhou, Chenghu}, 
 *    booktitle={ACM International Conference on Research and Development in Information Retrieval (SIGIR)}, 
 *    year={2025 } 
 * } 
 * 
 * Copyright belongs to ACEmap, Shanghai Jiao Tong University
 */

import Vue from "vue";
import App from "./App.vue";
import router from "./router";
import store from "./store";
import ElementUI from "element-ui";
import "element-ui/lib/theme-chalk/index.css";
import VueCookies from "vue-cookies";
import VueClipboard from 'vue-clipboard2'
import VueI18n from 'vue-i18n';
import cnJSON from "./static/cn"
import enJSON from "./static/en"
Vue.use(VueClipboard)
Vue.use(ElementUI);
Vue.use(VueCookies);
Vue.use(VueI18n);
Vue.config.productionTip = false;

const i18n = new VueI18n({
    fallbackLocale: 'en', // 预设的语言环境
    defaultLocale: 'en',
    locale: ['en', 'cn'], // 语言环境
    globalInjection: true, // 全局注册$t方法
    messages: {
        en: enJSON,
        cn: cnJSON,
    }
});
new Vue({
    router,
    store,
    i18n,
    render: (h) => h(App),
}).$mount("#app");