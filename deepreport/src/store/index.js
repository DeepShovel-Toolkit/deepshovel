import Vue from "vue";
import Vuex from "vuex";

Vue.use(Vuex);

export default new Vuex.Store({
    state: {
        username: '',
        language: '',
        userLevel: ''
    },
    mutations: {
        SET_NAME: (state, name) => {
            state.username = name
        },
        SET_LANGUAGE: (state, language) => {
            state.language = language
        },
        SET_USER_LEVEL: (state, level) => {
            state.userLevel = level
        }
    },
    actions: {},
    modules: {},
});